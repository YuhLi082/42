"""Load the persisted BM25 index and run top-k searches."""

import json
import os
from typing import List

import bm25s

from src.indexer import BM25_DIR, CHUNKS_FILE
from src.models import Chunk, MinimalSource
from src.tokenizer import tokenize


class Retriever:
    """BM25 search over the chunks saved by the indexer."""

    def __init__(self, index_dir: str) -> None:
        """Load the BM25 model and chunk table from index_dir.

        Args:
            index_dir: Directory written by build_index.

        Raises:
            FileNotFoundError: If the index has not been built yet.
        """
        bm25_path = os.path.join(index_dir, BM25_DIR)
        chunks_path = os.path.join(index_dir, CHUNKS_FILE)
        if not os.path.isdir(bm25_path) or not os.path.isfile(chunks_path):
            raise FileNotFoundError(
                f"no index found in {index_dir}, run the index command first"
            )
        self.bm25 = bm25s.BM25.load(bm25_path)
        with open(chunks_path, encoding="utf-8") as f:
            self.chunks = [Chunk.model_validate(c) for c in json.load(f)]

    def search(self, query: str, k: int) -> List[Chunk]:
        """Return the k chunks that best match the query.

        Args:
            query: Natural-language question.
            k: Number of results wanted.

        Returns:
            Best chunks first. Empty when k <= 0 or when no query
            term exists in the index.
        """
        if k <= 0:
            return []
        tokens = [t for t in tokenize(query) if t in self.bm25.vocab_dict]
        if not tokens:
            return []
        k = min(k, len(self.chunks))
        ids, _ = self.bm25.retrieve([tokens], k=k, show_progress=False)
        return [self.chunks[int(i)] for i in ids[0]]

    def search_sources(self, query: str, k: int) -> List[MinimalSource]:
        """Run search and convert the chunks to MinimalSource objects.

        Args:
            query: Natural-language question.
            k: Number of results wanted.

        Returns:
            Source locations, best first.
        """
        return [
            MinimalSource(
                file_path=c.file_path,
                first_character_index=c.start,
                last_character_index=c.end,
            )
            for c in self.search(query, k)
        ]
