"""Sanity-check chunk_markdown on a real file (dev tool)."""

import sys

from src.chunking import chunk_file


def main(path: str, max_size: int = 2000) -> None:
    """Print chunk spans and verify the two invariants."""
    with open(path, encoding="utf-8", newline="") as f:
        text = f.read()
    chunks = chunk_file(path, text, max_size)
    for c in chunks:
        assert c.text == text[c.start:c.end], "text/offset mismatch"
        assert len(c.text) <= max_size, "chunk too long"
        first_line = c.text.strip().splitlines()[0][:60]
        print(f"[{c.start:>6}:{c.end:>6}] {c.end - c.start:>5}  {first_line}")
    print(f"\n{len(chunks)} chunks, file length {len(text)}")


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 2000)
