"""Present the supported Lab07 policy scenarios using only cited source text."""

import re

from assistant_core.rag.chunker import Chunk


def present_policy_answer(question: str, chunks: list[Chunk], default: str) -> str:
    """Clarify credit eligibility and retain the complete card replacement procedure.

    Unrecognised questions/source wording keep the normal answer. Never infer full
    thesis eligibility from credits alone: GPA and registration dates also matter.
    """
    q = question.lower()
    for chunk in chunks:
        title = chunk.title.lower()
        if "thesis registration" in title and re.search(r"\bthesis\b", q):
            credits = re.search(r"\bwith\s+(\d+)\s+(?:accumulated\s+)?credits\b", q)
            minimum = re.search(r"\bat least\s+(\d+)\s+accumulated credits\b", chunk.text, re.I)
            if credits and minimum and re.search(r"\b(register|registration)\b", q):
                count, required = int(credits[1]), int(minimum[1])
                if count < required:
                    conclusion = (
                        f"No. With {count} credits, you do not meet the minimum of {required} accumulated credits."
                    )
                else:
                    conclusion = (
                        f"Your {count} credits meet the minimum of {required} accumulated credits. "
                        "You must also satisfy the other thesis registration requirements."
                    )
                return f"{conclusion}\n\n{chunk.title}: {chunk.text}"
        if (
            "student card replacement" in title
            and "student card" in q
            and re.search(r"\b(lost|replace|replacement)\b", q)
        ):
            return f"{chunk.title}: {chunk.text}"
    return default
