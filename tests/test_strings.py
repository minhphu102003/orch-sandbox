import pytest

from strings import slugify, summarize


def test_slugify_vietnamese_diacritics() -> None:
    assert slugify("ĐÂY là Ví Dụ!") == "day-la-vi-du"


def test_slugify_all_vietnamese_tones() -> None:
    assert slugify("Phòng Truyền Thống ư ơ ệ ỹ") == "phong-truyen-thong-u-o-e-y"


def test_slugify_uppercase_ascii() -> None:
    assert slugify("Hello World") == "hello-world"


def test_slugify_keeps_digits() -> None:
    assert slugify("Release 2 Notes v1.0") == "release-2-notes-v1-0"


def test_slugify_special_characters_become_dash() -> None:
    assert slugify("a@b#c$d%e") == "a-b-c-d-e"


def test_slugify_collapses_repeated_dashes() -> None:
    assert slugify("foo ---...--- bar") == "foo-bar"


def test_slugify_strips_leading_and_trailing_dashes() -> None:
    assert slugify("!!! hello ---") == "hello"


def test_slugify_extra_whitespace() -> None:
    assert slugify("   a    b\tc\nd  ") == "a-b-c-d"


def test_slugify_empty_string() -> None:
    assert slugify("") == ""


def test_slugify_only_special_characters() -> None:
    assert slugify("!@#$%^&*()_+=~`)") == ""


def test_slugify_only_dashes_and_spaces() -> None:
    assert slugify(" - - -- ") == ""


def test_summarize_fewer_words_than_limit() -> None:
    assert summarize("một hai ba", 10) == "một hai ba"


def test_summarize_exact_word_count() -> None:
    assert summarize("một hai ba", 3) == "một hai ba"


def test_summarize_truncates_to_max_words() -> None:
    assert summarize("a b c d e f", 3) == "a b c"


def test_summarize_boundary_one_word() -> None:
    assert summarize("  alpha   beta  ", 1) == "alpha"


def test_summarize_normalizes_extra_whitespace() -> None:
    assert summarize("  a\t\tb \n c   d ", 4) == "a b c d"


def test_summarize_empty_text() -> None:
    assert summarize("", 5) == ""
    assert summarize("   \t\n  ", 5) == ""


def test_summarize_zero_raises() -> None:
    with pytest.raises(ValueError, match="max_words must be positive"):
        summarize("a b c", 0)


def test_summarize_negative_raises() -> None:
    with pytest.raises(ValueError, match="max_words must be positive"):
        summarize("a b c", -3)
