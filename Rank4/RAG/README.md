*This project has been created as part of the 42 curriculum by yuhli.*

# RAG against the machine

## Description

This retrieval-augmented generation (RAG) system answers questions about the vLLM codebase. It indexes source code and documentation, ranks relevant passages with BM25, and can pass those passages to a local language model. Search results include a source path and character offsets so each passage can be traced back to the original file.

## Instructions

Run the commands from the project root, alongside `pyproject.toml` and `src/`. Install Python 3.10 or later and `uv`, then install the project dependencies.

```bash
uv sync
```

`uv sync` installs everything, including PyTorch (CPU-only build, configured in `pyproject.toml`) and Transformers. The first `answer` run downloads the `Qwen/Qwen3-0.6B` weights (about 1.2 GB) into the Hugging Face cache.

On machines with a small home quota, move the caches to a larger disk before running `uv sync`:

```bash
export UV_CACHE_DIR=/path/with/space/.cache/uv
export UV_PYTHON_INSTALL_DIR=/path/with/space/.local/uv-python
export HF_HOME=/path/with/space/.cache/huggingface
```

### Makefile rules

| Rule | Action |
|---|---|
| `make install` | Install dependencies with `uv sync` |
| `make run` | Run the CLI (`uv run python -m src`) |
| `make debug` | Run the CLI under `pdb` |
| `make clean` | Remove `__pycache__` and `.mypy_cache` |
| `make lint` | `flake8 .` and `mypy` with the required flags |
| `make lint-strict` | `flake8 .` and `mypy --strict` |

### Prepare the corpus, datasets, and Moulinette

From the project root, run the commands below with `unzip` installed. These paths assume the three ZIP files are in `~/Downloads`. The Moulinette command selects the Ubuntu build.

```bash
mkdir -p data/raw data/datasets
unzip -q ~/Downloads/vllm-0.10.1.zip -d data/raw/
```

Choose the dataset setup that matches your ZIP file.

#### Public dataset

These commands assume there are no existing `AnsweredQuestions` or `UnansweredQuestions` directories directly under `data/datasets/`.

```bash
unzip -q ~/Downloads/datasets_public.zip -d /tmp/ds
mv /tmp/ds/datasets_public/public/AnsweredQuestions data/datasets/
mv /tmp/ds/datasets_public/public/UnansweredQuestions data/datasets/
rm -rf /tmp/ds
ls -R data/datasets/
```

#### Private dataset

```bash
unzip -q ~/Downloads/datasets_private.zip -d data/datasets/
ls -R data/datasets/private/
```

This creates `data/datasets/private/AnsweredQuestions/` and `data/datasets/private/UnansweredQuestions/`, each with `dataset_docs_private.json` and `dataset_code_private.json`.

#### Moulinette and corpus check

```bash
unzip -q -j ~/Downloads/moulinette.zip moulinette-ubuntu -d . && mv moulinette-ubuntu moulinette && chmod +x moulinette
ls data/raw/vllm-0.10.1/docs | head -3
```

Check that the corpus is under `data/raw/vllm-0.10.1/` (and not nested one level deeper) and that `docs/` exists. Preserve the corpus directory names and original line endings so the stored paths and offsets match the reference sources.

## Example usage

All commands are run as `uv run python -m src <command> [options]`.

### 1. Build the index

```bash
uv run python -m src index --max_chunk_size 2000
```

The index is saved in `data/processed/` by default. `--max_chunk_size` must be between 1 and 2000. The `--raw_dir` and `--index_dir` options select other paths; pass the same `--index_dir` to later commands if you change it.

### 2. Search a single question

```bash
uv run python -m src search "What HTTP endpoint is used to dynamically load a LoRA adapter in vLLM?" --k 5
```

Search prints ranked file paths and half-open character ranges `[start:end]`.

### 3. Search a whole dataset

Public datasets:

```bash
uv run python -m src search_dataset \
  --dataset_path data/datasets/UnansweredQuestions/dataset_docs_public.json \
  --k 10 \
  --save_directory data/output/search_results/UnansweredQuestions

uv run python -m src search_dataset \
  --dataset_path data/datasets/UnansweredQuestions/dataset_code_public.json \
  --k 10 \
  --save_directory data/output/search_results/UnansweredQuestions
```

Private datasets:

```bash
uv run python -m src search_dataset \
  --dataset_path data/datasets/private/UnansweredQuestions/dataset_docs_private.json \
  --k 10 \
  --save_directory data/output/search_results/private

uv run python -m src search_dataset \
  --dataset_path data/datasets/private/UnansweredQuestions/dataset_code_private.json \
  --k 10 \
  --save_directory data/output/search_results/private
```

Batch search keeps the input filename in the output directory. Use separate output directories for datasets with the same filename.

### 4. Score with the Moulinette (official recall)

Student results first, ground-truth `AnsweredQuestions` file second.

Public datasets:

```bash
./moulinette evaluate_student_search_results \
  data/output/search_results/UnansweredQuestions/dataset_docs_public.json \
  data/datasets/AnsweredQuestions/dataset_docs_public.json \
  --k 10 --max_context_length 2000

./moulinette evaluate_student_search_results \
  data/output/search_results/UnansweredQuestions/dataset_code_public.json \
  data/datasets/AnsweredQuestions/dataset_code_public.json \
  --k 10 --max_context_length 2000
```

Private datasets:

```bash
./moulinette evaluate_student_search_results \
  data/output/search_results/private/dataset_docs_private.json \
  data/datasets/private/AnsweredQuestions/dataset_docs_private.json \
  --k 10 --max_context_length 2000

./moulinette evaluate_student_search_results \
  data/output/search_results/private/dataset_code_private.json \
  data/datasets/private/AnsweredQuestions/dataset_code_private.json \
  --k 10 --max_context_length 2000
```

The project never imports or calls the Moulinette; it is only run by hand, as above.

### 5. Local recall check (same rule as the Moulinette)

```bash
uv run python -m src evaluate \
  --student_search_results_path data/output/search_results/UnansweredQuestions/dataset_docs_public.json \
  --dataset_path data/datasets/AnsweredQuestions/dataset_docs_public.json

uv run python -m src evaluate \
  --student_search_results_path data/output/search_results/UnansweredQuestions/dataset_code_public.json \
  --dataset_path data/datasets/AnsweredQuestions/dataset_code_public.json
```

### 6. Generate answers

Single question:

```bash
uv run python -m src answer "What HTTP endpoint is used to dynamically load a LoRA adapter in vLLM?" --k 5
```

Expected output:

```
The HTTP endpoint used to dynamically load a LoRA adapter in vLLM is `/v1/load_lora_adapter`.

Sources:
  data/raw/vllm-0.10.1/docs/features/lora.md [4695:6100]
  ...
```

Whole dataset, from saved search results:

```bash
uv run python -m src answer_dataset \
  --student_search_results_path data/output/search_results/UnansweredQuestions/dataset_docs_public.json \
  --save_directory data/output/search_results_and_answer/UnansweredQuestions
```

The default model is `Qwen/Qwen3-0.6B` and runs on CPU (about 7 s per question). Use `--model_name` to select another compatible model.

### 7. Edge cases

Each of these prints a short message or an empty result, never a traceback:

```bash
uv run python -m src search "" --k 10                          # No results.
uv run python -m src search "asdfghjkl" --k 10                 # No results.
uv run python -m src answer "What is vLLM?" --k 0              # No relevant sources found, cannot answer.
uv run python -m src search_dataset --dataset_path /nonexistent.json   # Error: ... No such file or directory
uv run python -m src search "lora" --k abc                     # Error: --k must be an integer
uv run python -m src search "lora" --index_dir empty_dir       # Error: no index found ...
```

## System architecture

```
data/raw/ ──index──► chunking.py ──► tokenizer.py ──► BM25 (bm25s)
                                                       │
                                     data/processed/ ◄─┘  (bm25/ + chunks.json)
                                           │
question ──search──► retriever.py ─────────┘──► top-k sources
                                                       │
                       generator.py (Qwen3-0.6B) ◄─────┘──► answer
```

| Component | Role |
|---|---|
| `src/__main__.py` | Runs the CLI for indexing, searching, answering, and evaluation. Every command is wrapped so errors print one line instead of a traceback. |
| `src/chunking.py` | Splits corpus files into passages with source offsets. |
| `src/tokenizer.py` | Normalizes text into search terms using the same rules for indexing and queries. |
| `src/indexer.py` | Scans `.py`, `.md`, and `.txt` files and writes the BM25 index and `chunks.json`. |
| `src/retriever.py` | Loads the saved index and maps ranked chunk IDs back to sources. |
| `src/generator.py` | Builds a prompt from retrieved passages in rank order, subject to a context budget, and generates an answer. |
| `src/models.py` | Defines the Pydantic schemas for chunks, sources, datasets, and outputs. |
| `src/evaluate.py` | Measures local retrieval recall against reference passages. |

## Chunking strategy

- **Python** uses the abstract syntax tree (AST) to group statements and preserve function and class structure where possible. Each statement runs from its first line (decorators included) to the next statement; consecutive small statements are packed together up to the size limit. Oversized functions and classes are split recursively through their own body. Files that cannot be parsed fall back to character windows that prefer line breaks.
- **Markdown and plain text** are first split at Markdown headings outside fenced code blocks. A section shorter than 100 characters (for example a heading directly followed by a sub-heading) is merged into the next one. Long sections are then split into windows with a default overlap of 200 characters.
- Chunks with no letter or digit (for example a lone closing code fence) are dropped.
- Each chunk stores its original file path, text, and half-open range `[start:end]`, and its text is always exactly the file content between those offsets. The default maximum chunk size is 2,000 characters.

## Retrieval method

BM25 (Best Matching 25) ranks passages by the query terms they contain. Three factors influence the score.

| Factor | Effect |
|---|---|
| Term frequency (TF) | A term appearing several times can raise the score. Each additional occurrence adds less than the previous one. |
| Inverse document frequency (IDF) | A term found in relatively few chunks can carry more weight than a term found throughout the corpus. |
| Length normalization | BM25 uses each chunk's indexed token count relative to the corpus average so longer chunks do not gain an advantage merely by containing more words. |

The score of a chunk D for a query Q is:

```
score(D, Q) = sum over each query term q of
              IDF(q) * tf * (k1 + 1) / (tf + k1 * (1 - b + b * |D| / avgdl))

IDF(q) = ln((N - n_q + 0.5) / (n_q + 0.5) + 1)
```

where `tf` is how many times `q` appears in D, `|D|` is the chunk length in tokens, `avgdl` the average chunk length, `N` the number of chunks and `n_q` the number of chunks containing `q`. The `bm25s` defaults are used: `k1 = 1.5` (how fast repeated terms stop adding score) and `b = 0.75` (how strongly long chunks are penalized).

BM25 was chosen over TF-IDF, the other method allowed by the subject, for its two improvements: term-frequency saturation, so an identifier repeated many times in one function does not dominate the ranking, and length normalization, so long chunks are not favored just because they contain more words.

In this project, each chunk is a BM25 document. The indexer tokenizes the **file path plus the chunk text**. The tokenizer lowercases terms, removes stopwords and single-character terms, and keeps both full identifiers and their split parts. For example, `splitSpan` yields `splitspan`, `split`, and `span`, while `split_span` yields `split_span`, `split`, and `span`. The two shared terms can match across naming styles.

At query time, the retriever uses the same tokenizer and drops terms missing from the index vocabulary. If no terms remain, or if `k` is 0, it returns an empty list. Otherwise, `bm25s` ranks the chunks and the retriever returns the top `k` chunk IDs as source paths and offsets. BM25 matches terms, so a paraphrase with no shared terms can be missed.

## Design decisions

- Persist the BM25 index and chunk metadata so repeated searches can reuse them without reprocessing the corpus.
- Index the file path alongside the text so module and filename terms can contribute to the ranking.
- Index only `.py`, `.md`, and `.txt`: every reference source in the public datasets uses one of these extensions.
- Keep retrieval independent from model loading. `torch` and `transformers` are imported only inside the answer commands, so `index`, `search`, and `evaluate` start fast.
- Use greedy decoding and disable Qwen3's thinking mode, so the same question always gives the same answer and no `<think>` block appears.

## Challenges faced

- **Identifier spelling.** Natural-language questions and code often write the same name differently. Keeping whole names and split parts supports both styles.
- **Chunk boundaries.** Fixed-size cuts can separate a function from its surrounding code. AST boundaries, Markdown headings, and newline-aware windows reduce unnecessary splits.
- **Source alignment.** Converting line endings or changing file paths can prevent retrieved sources from matching the reference. The reader preserves original line endings and the index stores the original character ranges.
- **Incomplete corpus.** Extracting the vLLM archive with a Windows tool silently dropped the whole `docs/` directory. Extracting with `unzip` fixed it.
- **Ctrl+C traceback.** Importing `torch` at module level took several seconds before the CLI's error handling was active. Moving the import inside the answer commands fixed it.

## Performance analysis

The evaluator counts a reference passage as found when at least one of the top `k` results has the same file path and overlaps the reference with an intersection-over-union (IoU) of at least 0.05. It averages the fraction of reference passages found over all reference questions.

Recall measured with the Moulinette (`max_chunk_size` 2000, k = 10 retrieved):

| Dataset | Recall@1 | Recall@3 | Recall@5 | Recall@10 | Required @5 |
|---|---|---|---|---|---|
| docs public | 0.650 | 0.780 | **0.830** | 0.860 | 0.80 |
| code public | 0.525 | 0.747 | **0.808** | 0.879 | 0.50 |
| docs private | 0.610 | 0.780 | **0.820** | 0.860 | 0.80 |
| code private | 0.470 | 0.690 | **0.770** | 0.850 | 0.50 |

Runtime on a 42 campus machine:

| Metric | Measured | Required |
|---|---|---|
| Indexing (1969 files, 15917 chunks) | ~12 s | ≤ 5 min |
| Retrieval, 100 questions | < 1 s (plus ~2 s to load the index) | ≤ 90 s for 200 |
| Answer generation | ~7 s per question | — |

Effect of chunk size (public datasets, Recall@5):

| `max_chunk_size` | Chunks | docs | code |
|---|---|---|---|
| **2000** (default) | 15917 | 0.830 | **0.808** |
| 1500 | 20681 | 0.830 | 0.778 |
| 1000 | 30231 | **0.840** | 0.788 |

Smaller chunks barely change docs recall, because a Markdown section usually covers one topic. Code recall drops by 2 to 3 points, because a function's name and the terms in its body can end up in different chunks. 2000 is kept as the default: best on code, and the smallest, fastest index.

## Resources

- [Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks (Lewis et al., 2020)](https://arxiv.org/abs/2005.11401)
- [The Probabilistic Relevance Framework: BM25 and Beyond](https://doi.org/10.1561/1500000019)
- [BM25S](https://github.com/xhluca/bm25s)
- [Python AST documentation](https://docs.python.org/3/library/ast.html)
- [Qwen3-0.6B model card](https://huggingface.co/Qwen/Qwen3-0.6B)
- [Hugging Face Transformers: text generation](https://huggingface.co/docs/transformers/main_classes/text_generation)
- [Python Fire](https://github.com/google/python-fire)
- [Pydantic documentation](https://docs.pydantic.dev/)

**Use of AI.** 
ChatGPT helped draft this README, docsting and explain the tokenizer and BM25 retrieval flow.