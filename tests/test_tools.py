# pyrefly: ignore[missing-import]
import pytest

from assistant_core.errors import InvalidRequest
from assistant_core.tools import parse_credits, tuition


def test_parse_with_retake():
    assert parse_credits("tuition for 18 credits and 2 retake") == (18, 2)


def test_parse_without_retake():
    assert parse_credits("fee for 18 credits") == (18, 0)


def test_parse_no_credits():
    with pytest.raises(InvalidRequest):
        parse_credits("tuition please")


def test_tuition_value():
    assert tuition(18, 2, 450_000, 1.5, 30) == 9_450_000


@pytest.mark.parametrize("credits", [0, 31])
def test_tuition_out_of_range(credits):
    with pytest.raises(InvalidRequest):
        tuition(credits, 0, 450_000, 1.5, 30)


@pytest.mark.parametrize(
    "text",
    [
        "tuition for -5 credits",
        "tuition for - 5 credits",
        "tuition for \u22125 credits",
        "tuition for 18 credits and -2 retake",
        "tuition for 18 credits and - 2 retake",
    ],
)
def test_parse_rejects_negative_quantities(text):
    with pytest.raises(InvalidRequest, match="cannot be negative"):
        parse_credits(text)


@pytest.mark.parametrize("retake", [-1, 31])
def test_tuition_retake_out_of_range(retake):
    with pytest.raises(InvalidRequest, match="Retake credits"):
        tuition(18, retake, 450_000, 1.5, 30)


@pytest.mark.parametrize(("retake", "expected"), [(0, 8_100_000), (30, 28_350_000)])
def test_tuition_retake_boundaries(retake, expected):
    assert tuition(18, retake, 450_000, 1.5, 30) == expected
