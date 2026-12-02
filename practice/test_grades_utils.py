"""Happy-path and regression tests for the Lab 8 grade utilities."""

from grades_utils import add_grade, average, letter, top_n


def test_average_happy():
    assert average([8, 9, 10]) == 9.0


def test_top_n_happy():
    assert top_n({"An": 9, "Binh": 7, "Chi": 8}, 3)[0] == "An"


def test_add_grade_happy():
    assert add_grade("An", 8.0, {}) == {"An": [8.0]}


def test_letter():
    assert [letter(x) for x in (9, 7.5, 6, 4.5, 2)] == ["A", "B", "C", "D", "F"]


def test_bug1_average_empty():
    assert average([]) == 0.0


def test_bug2_top_n_returns_n():
    scores = {"Chi": 8, "Dung": 6, "Binh": 8, "An": 9}
    assert top_n(scores, 3) == ["An", "Binh", "Chi"]
    assert top_n(scores, 1) == ["An"]


def test_bug3_add_grade_new_book_each_time():
    class_a = add_grade("An", 8.0)
    class_b = add_grade("Binh", 6.0)
    assert class_a == {"An": [8.0]}
    assert class_b == {"Binh": [6.0]}
    add_grade("An", 9.0, class_a)
    assert class_a["An"] == [8.0, 9.0]
