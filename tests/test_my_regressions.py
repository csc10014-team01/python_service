"""Part E (dknhu): regressions for the three recorded Lab07 observations.

See worksheets/user_test_observations.md and worksheets/lab08/failure_catalogue.md.
Use the real sample knowledge base: the small conftest handbook has different rules.
"""

from pathlib import Path

import httpx
import pytest

from assistant_core.llm import StubLLM
from assistant_core.models import Message
from assistant_core.service import build_service
from ui.api_client import AssistantClient
from ui.logic import format_sources

DATA = Path(__file__).resolve().parents[1] / "data"


@pytest.fixture
def lab07_service(settings):
    return build_service(settings.model_copy(update={"data_dir": DATA, "kb_dir": DATA / "kb"}))


def test_thesis_question_without_enough_credits_gives_direct_no(lab07_service):
    """E-01: quoting the regulation did not tell the user whether 118 is enough."""
    result = lab07_service.handle(Message(text="Can I register my thesis with 118 credits?"))
    assert result.answer.startswith("No.")
    assert "118" in result.answer and "120" in result.answer
    assert "GPA" in result.answer and "2.0" in result.answer
    assert {s.id for s in result.sources} == {"H26#5.3"}


def test_sources_explain_document_code_with_readable_document_name(lab07_service):
    """E-02: a technical section identifier alone did not explain its origin."""
    result = lab07_service.handle(Message(text="Can I register my thesis with 118 credits?"))
    displayed = format_sources([s.model_dump() for s in result.sources])
    assert "Student Handbook 2026" in displayed
    assert "H26#5.3" in displayed and "5.3 Thesis registration" in displayed


def test_lost_card_answer_does_not_omit_fee_and_processing_time(lab07_service):
    """E-03: the reply stopped after the office, omitting the source's next sentence."""
    result = lab07_service.handle(Message(text="I lost my student card"))
    assert "Student Affairs" in result.answer and "I.102" in result.answer
    assert "50,000 VND" in result.answer
    assert "3 working days" in result.answer
    assert {s.id for s in result.sources} == {"S26#3"}


@pytest.mark.parametrize("credits", [119, 120, 121])
def test_thesis_credit_boundary_does_not_approve_without_other_requirements(lab07_service, credits):
    result = lab07_service.handle(Message(text=f"Can I register my thesis with {credits} credits?"))
    if credits < 120:
        assert result.answer.startswith("No.")
    else:
        assert result.answer.startswith(f"Your {credits} credits meet the minimum of 120 accumulated credits.")
        assert "other thesis registration requirements" in result.answer
    assert "GPA" in result.answer and "2.0" in result.answer


@pytest.mark.parametrize("mode", ["retrieval", "unavailable", "invalid-output"])
def test_policy_details_survive_when_llm_is_unavailable(lab07_service, mode):
    lab07_service.rag.llm = {
        "retrieval": None,
        "unavailable": StubLLM(fail=True),
        "invalid-output": StubLLM(garbage=True),
    }[mode]
    thesis = lab07_service.handle(Message(text="Can I register my thesis with 118 credits?"))
    card = lab07_service.handle(Message(text="I lost my student card"))
    assert thesis.answer.startswith("No.")
    assert "50,000 VND" in card.answer and "3 working days" in card.answer
    for result in (thesis, card):
        assert result.path == "retrieval"
        assert result.degraded == (mode != "retrieval")
        assert result.sources and not result.escalate


def test_card_procedure_is_preserved_through_ui_client(lab07_service):
    response = lab07_service.handle(Message(text="I lost my student card"))
    payload = {**response.model_dump(), "request_id": "lab07-card"}
    client = AssistantClient(transport=httpx.MockTransport(lambda request: httpx.Response(200, json=payload)))
    try:
        result = client.ask("I lost my student card", "lab08-dknhu")
    finally:
        client._http.close()
    assert result.ok
    assert "50,000 VND" in result.answer and "3 working days" in result.answer
    displayed = format_sources(result.sources)
    assert "Campus Services 2026" in displayed and "S26#3" in displayed


def test_unknown_document_and_empty_sources_still_display_safely():
    assert format_sources([]) == ""
    assert format_sources([{"id": "NEW#1", "title": "New policy"}]) == "Sources: NEW#1 - New policy"


def test_policy_details_follow_changed_sources_instead_of_hardcoded_values(settings, tmp_path):
    handbook = (DATA / "kb" / "handbook_2026.md").read_text(encoding="utf-8")
    services = (DATA / "kb" / "services_2026.md").read_text(encoding="utf-8")
    (tmp_path / "handbook.md").write_text(handbook.replace("120 accumulated", "110 accumulated"), encoding="utf-8")
    (tmp_path / "services.md").write_text(
        services.replace("50,000 VND", "60,000 VND").replace("3 working days", "5 working days"), encoding="utf-8"
    )
    service = build_service(settings.model_copy(update={"data_dir": DATA, "kb_dir": tmp_path}))
    thesis = service.handle(Message(text="Can I register my thesis with 118 credits?"))
    card = service.handle(Message(text="I lost my student card"))
    assert thesis.answer.startswith("Your 118 credits meet the minimum of 110 accumulated credits.")
    assert "120" not in thesis.answer
    assert "60,000 VND" in card.answer and "5 working days" in card.answer
    assert "50,000" not in card.answer and "3 working days" not in card.answer


def test_unknown_question_still_escalates_without_invented_policy_details(lab07_service):
    result = lab07_service.handle(Message(text="what is the capital of France"))
    assert result.path == "abstain" and result.escalate
    assert result.sources == []


def test_example_greeting_still_works(service):
    """Example: a control case that must never break."""
    assert "Hello" in service.handle(Message(text="hi")).answer
