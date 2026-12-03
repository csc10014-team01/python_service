import pytest

# pyrefly: ignore[missing-import]
from assistant_core.models import Intent
from assistant_core.router import route

OFFICES = {"library", "registrar"}


def test_greeting():
    assert route("Hello!", OFFICES) == Intent.GREETING


def test_fee():
    assert route("Tuition for 18 credits", OFFICES) == Intent.FEE


def test_office():
    assert route("Where is the library?", OFFICES) == Intent.OFFICE


def test_rule():
    assert route("thesis registration credits", OFFICES) == Intent.RULE


def test_route_empty_text():
    assert route("", OFFICES) == Intent.RULE


def test_route_empty_office_set():
    assert route("Where is the library?", set()) == Intent.RULE


def test_route_zero_is_not_text():
    with pytest.raises(TypeError, match="text must be a string"):
        route(0, OFFICES)


def test_route_very_long_text():
    assert route("a" * 100_000 + " tuition", OFFICES) == Intent.FEE


def test_route_vietnamese_text_with_punctuation_and_whitespace():
    assert route(" \tỞ đâu có THƯ VIỆN?! \n", {"thư viện"}) == Intent.OFFICE


def test_route_greeting_with_space_before_punctuation():
    assert route(" \tHello  ?! \n", OFFICES) == Intent.GREETING


def test_route_rejects_none():
    with pytest.raises(TypeError, match="text must be a string"):
        route(None, OFFICES)


def test_route_ignores_empty_office_name():
    assert route("thesis registration credits", {"", "registrar"}) == Intent.RULE
