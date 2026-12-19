"""Recall@k computation for local testing (not the official grader)."""

from typing import Dict, List

from src.models import MinimalSource

IOU_THRESHOLD = 0.05


def iou(a: MinimalSource, b: MinimalSource) -> float:
    """Intersection over union of two spans; 0 for different files.
    """
    if a.file_path != b.file_path:
        return 0.0
    inter = max(0, min(a.last_character_index, b.last_character_index)
                - max(a.first_character_index, b.first_character_index))
    union = ((a.last_character_index - a.first_character_index)
             + (b.last_character_index - b.first_character_index) - inter)
    return inter / union if union > 0 else 0.0


def recall_at_k(
    retrieved: List[MinimalSource], expected: List[MinimalSource], k: int
) -> float:
    """Share of expected sources matched by one of the top-k results.
    """
    if not expected:
        return 0.0
    top = retrieved[:k]
    found = sum(
        1 for e in expected
        if any(iou(r, e) >= IOU_THRESHOLD for r in top)
    )
    return found / len(expected)


def mean_recalls(
    retrieved: Dict[str, List[MinimalSource]],
    expected: Dict[str, List[MinimalSource]],
    ks: List[int],
) -> Dict[int, float]:
    """Average recall@k over all ground-truth questions.
    A question missing from retrieved counts as recall 0.
    """
    if not expected:
        return {k: 0.0 for k in ks}
    return {
        k: sum(recall_at_k(retrieved.get(qid, []), sources, k)
               for qid, sources in expected.items()) / len(expected)
        for k in ks
    }
