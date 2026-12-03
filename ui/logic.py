"""UI logic without Streamlit, so it can be unit-tested."""

from __future__ import annotations

from ui.api_client import ChatResult

WELCOME = (
    "Hi! I can answer questions about fees, offices and the student handbook. "
    "Try: “Can I register my thesis with 118 credits?”"
)
EXAMPLES = [
    "Can I register my thesis with 118 credits?",
    "Tuition for 18 credits and 2 retake",
    "Where is the library?",
    "I lost my student card",
]

DOCUMENT_NAMES = {
    "H26": "Student Handbook 2026 (sample)",
    "F26": "Tuition and Fees 2026 (sample)",
    "S26": "Campus Services 2026 (sample)",
}


def validate_input(text: str) -> str | None:
    """Return an error message for bad input, or None if it is fine."""
    t = text.strip()
    if not t:
        return "Please type a question."
    if len(t) > 2000:
        return "Your question is too long (max 2000 characters)."
    return None


def format_sources(sources: list[dict]) -> str:
    """Explain known document codes, preserving section IDs and unknown sources."""
    if not sources:
        return ""
    labels = []
    for source in sources:
        source_id = source["id"]
        doc_id = source_id.split("#", 1)[0]
        document = DOCUMENT_NAMES.get(doc_id)
        label = f"{document} ({source_id})" if document else source_id
        labels.append(f"{label} - {source['title']}")
    return "Sources: " + "; ".join(labels)


def status_note(result: ChatResult) -> str | None:
    """A short note shown under the answer, explaining special situations."""
    if result.escalate:
        return "I could not find this in the official documents. A staff member can help: Training Office, room I.101."
    if result.degraded:
        return "Shown directly from the source document (the AI helper was unavailable)."
    return None
