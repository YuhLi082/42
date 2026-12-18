"""Build and persist the BM25 index over the corpus."""

import json
import os
from typing import List

import bm25s
from tqdm import tqdm

from src.chunking import chunk_file
from src.models import Chunk
from src.tokenizer import tokenize

INDEXED_EXTENSIONS = (".py", ".md", ".txt")
CHUNKS_FILE = "chunks.json"
BM25_DIR = "bm25"


def collect_files(raw_dir: str) -> List[str]:
    """List corpus files to index, in a stable order.

    Args:
        raw_dir: Root of the raw corpus, e.g. data/raw.

    Returns:
        Paths written as raw_dir/..., matching the ground truth.
    """
    paths: List[str] = []
    for root, dirs, files in os.walk(os.path.normpath(raw_dir)):
        dirs.sort()
        for name in sorted(files):
            if name.endswith(INDEXED_EXTENSIONS):
                paths.append(os.path.join(root, name))
    return paths


def build_index(raw_dir: str, output_dir: str, max_chunk_size: int) -> int:
    """Chunk every corpus file, build BM25 and save both to disk.

    Args:
        raw_dir: Root of the raw corpus.
        output_dir: Directory receiving the index files.
        max_chunk_size: Maximum chunk width in characters.

    Returns:
        Number of chunks indexed.

    Raises:
        ValueError: If no chunk could be produced.
    """
    chunks: List[Chunk] = []
    for path in tqdm(collect_files(raw_dir), desc="Chunking"):
        try:
            with open(path, encoding="utf-8", newline="") as f:
                text = f.read()
        except (OSError, UnicodeDecodeError):
            continue
        chunks.extend(chunk_file(path, text, max_chunk_size))
    if not chunks:
        raise ValueError(f"no indexable files found under {raw_dir}")

    corpus_tokens = [
        tokenize(chunk.file_path + "\n" + chunk.text)
        for chunk in tqdm(chunks, desc="Tokenizing")
    ]
    bm25 = bm25s.BM25()
    bm25.index(corpus_tokens)

    os.makedirs(output_dir, exist_ok=True)
    bm25.save(os.path.join(output_dir, BM25_DIR))
    with open(os.path.join(output_dir, CHUNKS_FILE), "w",
              encoding="utf-8") as f:
        json.dump([chunk.model_dump() for chunk in chunks], f)
    return len(chunks)
