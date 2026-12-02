from apps.api.utils.text_utils import find_span


def test_exact_and_case_insensitive():
    text = "The Vendor shall deliver."
    assert find_span(text, "vendor SHALL") == (4, 16)
    assert text[4:16] == "Vendor shall"


def test_whitespace_and_quote_styles_map_back_to_original_text():
    text = "The Vendor’s   liability\nis  unlimited."
    start, end = find_span(text, "vendor's liability is unlimited")
    assert text[start:end] == "Vendor’s   liability\nis  unlimited"


def test_missing_or_empty_needle():
    assert find_span("abc", "xyz") is None
    assert find_span("abc", "   ") is None


def test_characters_that_lowercase_to_two_keep_indexes_right():
    text = "İstanbul courts shall decide."
    start, end = find_span(text, "courts shall")
    assert text[start:end] == "courts shall"
