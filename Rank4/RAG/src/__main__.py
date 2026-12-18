"""Command-line interface: uv run python -m src <command> [options]."""

import functools
import os
import sys
from typing import Any, Callable, TypeVar, cast

import fire
from tqdm import tqdm

from src.evaluate import mean_recalls
from src.indexer import build_index
from src.models import (
    AnsweredQuestion,
    MinimalAnswer,
    MinimalSearchResults,
    RagDataset,
    StudentSearchResults,
    StudentSearchResultsAndAnswer,
)
from src.retriever import Retriever

F = TypeVar("F", bound=Callable[..., None])
MAX_CHUNK_LIMIT = 2000
DEFAULT_MODEL = "Qwen/Qwen3-0.6B"


def _safe(func: F) -> F:
    """Turn any exception raised by a command into a short error line.

    Args:
        func: A CLI command.

    Returns:
        The wrapped command, exiting with status 1 on failure.
    """
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> None:
        try:
            func(*args, **kwargs)
        except KeyboardInterrupt:
            print("Interrupted.", file=sys.stderr)
            sys.exit(130)
        except Exception as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)
    return cast(F, wrapper)


def _check_int(name: str, value: Any, low: int, high: int) -> int:
    """Validate that value is an int within [low, high].

    Args:
        name: Option name, used in the error message.
        value: Value received from the command line.
        low: Smallest allowed value.
        high: Largest allowed value.

    Returns:
        The validated value.

    Raises:
        ValueError: If value is not an int or out of range.
    """
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"--{name} must be an integer, got {value!r}")
    if not low <= value <= high:
        raise ValueError(f"--{name} must be between {low} and {high}")
    return value


class RagCLI:
    """Retrieval-augmented question answering over the vLLM codebase."""

    @_safe
    def index(
        self,
        max_chunk_size: int = 2000,
        raw_dir: str = "data/raw",
        index_dir: str = "data/processed",
    ) -> None:
        """Chunk the corpus and build the BM25 index."""
        size = _check_int("max_chunk_size", max_chunk_size, 1,
                          MAX_CHUNK_LIMIT)
        count = build_index(raw_dir, index_dir, size)
        print(f"Ingestion complete! {count} chunks indexed. "
              f"Indices saved under {index_dir}/")

    @_safe
    def search(
        self, query: str, k: int = 10, index_dir: str = "data/processed"
    ) -> None:
        """Print the top-k sources for a single question."""
        k = _check_int("k", k, 0, 10_000)
        sources = Retriever(index_dir).search_sources(str(query), k)
        if not sources:
            print("No results.")
        for rank, s in enumerate(sources, 1):
            print(f"{rank}. {s.file_path} "
                  f"[{s.first_character_index}:{s.last_character_index}]")

    @_safe
    def search_dataset(
        self,
        dataset_path: str,
        k: int = 10,
        save_directory: str = "data/output/search_results",
        index_dir: str = "data/processed",
    ) -> None:
        """Search every question of a dataset and save the results."""
        k = _check_int("k", k, 0, 10_000)
        with open(dataset_path, encoding="utf-8") as f:
            dataset = RagDataset.model_validate_json(f.read())
        retriever = Retriever(index_dir)
        results = [
            MinimalSearchResults(
                question_id=q.question_id,
                question=q.question,
                retrieved_sources=retriever.search_sources(q.question, k),
            )
            for q in tqdm(dataset.rag_questions, desc="Searching")
        ]
        output = StudentSearchResults(search_results=results, k=k)
        os.makedirs(save_directory, exist_ok=True)
        out_path = os.path.join(save_directory,
                                os.path.basename(dataset_path))
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(output.model_dump_json(indent=2))
        print(f"Saved student_search_results to {out_path}")

    @_safe
    def answer(
        self,
        query: str,
        k: int = 5,
        index_dir: str = "data/processed",
        model_name: str = DEFAULT_MODEL,
    ) -> None:
        """Retrieve context for one question and answer it."""
        from src.generator import Generator
        k = _check_int("k", k, 0, 10_000)
        chunks = Retriever(index_dir).search(str(query), k)
        if not chunks:
            print("No relevant sources found, cannot answer.")
            return
        generator = Generator(model_name)
        print(generator.answer(str(query),
                               [(c.file_path, c.text) for c in chunks]))
        print("\nSources:")
        for c in chunks:
            print(f"  {c.file_path} [{c.start}:{c.end}]")

    @_safe
    def answer_dataset(
        self,
        student_search_results_path: str,
        save_directory: str = "data/output/search_results_and_answer",
        model_name: str = DEFAULT_MODEL,
    ) -> None:
        """Generate answers for every question of a search result file."""
        from src.generator import Generator, read_span
        with open(student_search_results_path, encoding="utf-8") as f:
            results = StudentSearchResults.model_validate_json(f.read())
        print(f"Loaded {len(results.search_results)} questions")
        generator = Generator(model_name)
        cache: dict[str, str] = {}
        answers = []
        for item in tqdm(results.search_results, desc="Answering"):
            contexts = [(s.file_path, read_span(s, cache))
                        for s in item.retrieved_sources]
            text = (generator.answer(item.question, contexts) if contexts
                    else "No relevant sources were found.")
            answers.append(MinimalAnswer(**item.model_dump(), answer=text))
        output = StudentSearchResultsAndAnswer(search_results=answers,
                                               k=results.k)
        os.makedirs(save_directory, exist_ok=True)
        out_path = os.path.join(save_directory,
                                os.path.basename(student_search_results_path))
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(output.model_dump_json(indent=2))
        print(f"Saved student_search_results_and_answer to {out_path}")

    @_safe
    def evaluate(
        self, student_search_results_path: str, dataset_path: str
    ) -> None:
        """Report recall@k of search results against a ground truth."""
        with open(student_search_results_path, encoding="utf-8") as f:
            results = StudentSearchResults.model_validate_json(f.read())
        with open(dataset_path, encoding="utf-8") as f:
            dataset = RagDataset.model_validate_json(f.read())
        expected = {
            q.question_id: q.sources for q in dataset.rag_questions
            if isinstance(q, AnsweredQuestion)
        }
        if not expected:
            raise ValueError(f"{dataset_path} has no answered questions")
        retrieved = {r.question_id: r.retrieved_sources
                     for r in results.search_results}
        ks = [k for k in (1, 3, 5, 10) if k <= results.k] or [results.k]
        print(f"Questions evaluated: {len(expected)}")
        for k, value in mean_recalls(retrieved, expected, ks).items():
            print(f"Recall@{k}: {value:.3f}")


def main() -> None:
    """Run the Fire CLI."""
    fire.Fire(RagCLI)


if __name__ == "__main__":
    main()
