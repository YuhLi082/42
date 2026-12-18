import ast
import re
import warnings
from typing import List, Optional, Tuple

from src.models import Chunk


def split_span(
        text: str, start: int, end: int, max_size: int, overlap: int = 0
) -> List[Tuple[int, int]]:
    """Split text[start:end] into windows of at most max_size chars.
    Cuts prefer line boundaries: within each window, the last newline
    in its second half is used as the cut point when there is one."""
    spans: List[Tuple[int, int]] = []
    pos = start
    while pos < end:
        limit = min(pos + max_size, end)
        if limit < end:
            cut = text.rfind("\n", pos + max_size // 2, limit)
            if cut != -1:
                limit = cut + 1
        spans.append((pos, limit))
        if limit >= end:
            break
        if end - limit > overlap:
            pos = max(limit - overlap, pos + 1)
        else:
            pos = limit
    return spans


_MD_HEADER = re.compile(r"#{1,6}\s")
_MD_FENCES = ("```", "~~~")
_MD_MIN_SECTION = 100


def _markdown_sections(text: str) -> List[Tuple[int, int]]:
    """A heading starts a new section if it is outside a fenced code block
    and far enough from the previous section start. Each range includes
    its start position and excludes its end position.
    """
    starts = [0]
    in_fence = False
    pos = 0
    for line in text.splitlines(keepends=True):
        stripped = line.lstrip()
        if stripped.startswith(_MD_FENCES):
            in_fence = not in_fence
        elif (not in_fence and _MD_HEADER.match(line)
              and pos - starts[-1] >= _MD_MIN_SECTION):
            starts.append(pos)
        pos += len(line)
    bounds = starts + [len(text)]
    return [(bounds[i], bounds[i + 1]) for i in range(len(starts))]


def chunk_markdown(
    file_path: str, text: str, max_size: int, overlap: int = 200
) -> List[Chunk]:
    """Chunk a Markdown/text file by headers, then by size."""
    chunks: List[Chunk] = []
    for sec_start, sec_end in _markdown_sections(text):
        for s, e in split_span(text, sec_start, sec_end, max_size, overlap):
            if any(ch.isalnum() for ch in text[s:e]):
                chunks.append(
                    Chunk(file_path=file_path, start=s, end=e, text=text[s:e])
                )
    return chunks


def _line_offsets(text: str) -> List[int]:
    """Return the starting character offset of each line.
    Use offsets[line_number - 1] to look up a 1-based line number.
    """
    offsets = [0]
    pos = text.find("\n")
    while pos != -1:
        offsets.append(pos + 1)
        pos = text.find("\n", pos + 1)
    return offsets


def _node_start(node: ast.stmt, offsets: List[int]) -> int:
    """Return the statement's starting character offset.
    For a decorated function or class, start at its first decorator.
    """
    line = node.lineno
    decorators = getattr(node, "decorator_list", [])
    if decorators:
        line = min(line, decorators[0].lineno)
    return offsets[line - 1]


def _body_pieces(
    body: List[ast.stmt], offsets: List[int], start: int, end: int
) -> List[Tuple[int, int, ast.stmt]]:
    """Cut [start, end) into one contiguous piece per statement.
    Each piece runs from its statement's first line to the next
    statement's first line. The first piece is stretched back to
    start, so text before the first statement is not lost.
    """
    starts = [_node_start(node, offsets) for node in body]
    starts[0] = start
    bounds = starts + [end]
    return [(bounds[i], bounds[i + 1], body[i]) for i in range(len(body))]


def _python_spans(
    text: str, body: List[ast.stmt], offsets: List[int],
    start: int, end: int, max_size: int
) -> List[Tuple[int, int]]:
    """Group statements into spans of at most max_size characters.
    """
    spans: List[Tuple[int, int]] = []
    group_start = group_end = start
    for s, e, node in _body_pieces(body, offsets, start, end):
        if e - s > max_size:
            if group_end > group_start:
                spans.append((group_start, group_end))
            if isinstance(
                node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)
            ):
                spans.extend(
                    _python_spans(text, node.body, offsets, s, e, max_size)
                )
            else:
                spans.extend(split_span(text, s, e, max_size))
            group_start = group_end = e
        elif e - group_start > max_size:
            spans.append((group_start, group_end))
            group_start, group_end = s, e
        else:
            group_end = e
    if group_end > group_start:
        spans.append((group_start, group_end))
    return spans


def chunk_python(file_path: str, text: str, max_size: int) -> List[Chunk]:
    """Chunk a Python file along its classes and functions.
    Falls back to plain size-based splitting when the file cannot be
    parsed (invalid syntax, null bytes, nesting too deep).
    """
    tree: Optional[ast.Module] = None
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            tree = ast.parse(text)
    except (SyntaxError, ValueError, RecursionError):
        tree = None

    if tree is not None and tree.body:
        spans = _python_spans(
            text, tree.body, _line_offsets(text), 0, len(text), max_size
        )
    else:
        spans = split_span(text, 0, len(text), max_size)

    return [
        Chunk(file_path=file_path, start=s, end=e, text=text[s:e])
        for s, e in spans
        if any(ch.isalnum() for ch in text[s:e])
    ]


def chunk_file(file_path: str, text: str, max_size: int) -> List[Chunk]:
    """Pick the chunking strategy from the file extension.
    """
    if file_path.endswith(".py"):
        return chunk_python(file_path, text, max_size)
    return chunk_markdown(file_path, text, max_size)
