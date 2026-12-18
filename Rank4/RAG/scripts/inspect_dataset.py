"""Quick look at a ground-truth dataset (dev tool, not graded)."""

import json
import sys
from collections import Counter
from pathlib import Path
from typing import List


def main(dataset_path: str) -> None:
    """Print stats about sources and show one example span."""
    with open(dataset_path, encoding="utf-8") as f:
        questions = json.load(f)["rag_questions"]
    print(f"questions: {len(questions)}")

    exts: Counter[str] = Counter()
    per_q: Counter[int] = Counter()
    lengths: List[int] = []
    for q in questions:
        sources = q.get("sources", [])
        per_q[len(sources)] += 1
        for s in sources:
            exts[Path(s["file_path"]).suffix] += 1
            lengths.append(
                s["last_character_index"] - s["first_character_index"])
    print("sources per question:", dict(per_q))
    print("extensions:", exts.most_common())
    if lengths:
        lengths.sort()
        print(f"span len min/median/max: {lengths[0]} / "
              f"{lengths[len(lengths) // 2]} / {lengths[-1]}")

    q = questions[0]
    s = q["sources"][0]
    print("\nQ:", q["question"])
    print("A:", q["answer"][:300])
    with open(s["file_path"], encoding="utf-8", newline="") as f:
        text = f.read()
    a, b = s["first_character_index"], s["last_character_index"]
    print(f"\n--- {s['file_path']} [{a}:{b}] ---")
    print("before:", repr(text[max(0, a - 30):a]))
    print(text[a:b])
    print("after:", repr(text[b:b + 30]))


if __name__ == "__main__":
    main(sys.argv[1])
