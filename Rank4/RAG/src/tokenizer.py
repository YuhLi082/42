"""Text tokenizer shared by indexing and retrieval."""

import re
from typing import List

_WORD = re.compile(r"[A-Za-z0-9_]+")
_CAMEL = re.compile(r"[A-Z]?[a-z]+|[A-Z]+(?![a-z])|[0-9]+")
_STOPWORDS = frozenset({
    "a", "an", "and", "are", "as", "at", "be", "by", "can", "do", "does",
    "for", "from", "how", "i", "if", "in", "is", "it", "of", "on", "or",
    "that", "the", "this", "to", "what", "when", "which", "with", "you",
})


def tokenize(text: str) -> List[str]:
    """Split text into lowercase search terms.

    Every identifier is kept whole and also broken into its
    snake_case and CamelCase parts. Stopwords and single
    characters are dropped.

    Args:
        text: Any question, code or documentation text.

    Returns:
        The list of terms, in order, with repetitions.
    """
    tokens: List[str] = []
    for word in _WORD.findall(text):
        tokens.append(word.lower())
        parts = [
            part.lower()
            for piece in word.split("_")
            for part in _CAMEL.findall(piece)
        ]
        if len(parts) > 1:
            tokens.extend(parts)
    return [t for t in tokens if len(t) > 1 and t not in _STOPWORDS]
