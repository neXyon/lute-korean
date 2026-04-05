"""
KoreanParser tests.
"""

import pytest

from lute.models.term import Term
from lute.parse.base import ParsedToken

from lute_korean_parser.parser import KoreanParser


@pytest.mark.skipif(not KoreanParser.is_supported(), reason="MeCab not available")
@pytest.mark.parametrize(
    "text,expected_count",
    [
        ("안녕하세요", 3),
        ("한국어", 1),
        ("한글", 1),
        ("안녕 하세요", 4),
    ],
)
def test_token_count(text, expected_count, korean):
    """
    token_count checks.
    """
    t = Term(korean, text)
    assert t.token_count == expected_count, text


def assert_tokens_equals(text, lang, expected):
    """
    Parsing a text using a language should give the expected parsed tokens.

    expected is given as array of:
    [ original_text, is_word, is_end_of_sentence ]
    """
    p = KoreanParser()
    actual = p.get_parsed_tokens(text, lang)
    print(actual)
    expected = [ParsedToken(*a) for a in expected]
    assert [str(a) for a in actual] == [str(e) for e in expected]


@pytest.mark.skipif(not KoreanParser.is_supported(), reason="MeCab not available")
def test_end_of_sentence_stored_in_parsed_tokens(korean):
    """
    ParsedToken is marked as EOS=True at ends of sentences.
    """
    s = "안녕하세요! 오늘은 날씨가 맑고 기분이 좋은 날입니다. 저는 새로운 것을 배우는 것을 좋아하고, 특히 언어 공부에 관심이 많습니다. 여러분은 요즘 어떤 것을 배우고 계신가요? 벌써 2024년입니다."

    expected = [
        ("안녕", True, False),
        ("하", False, False),
        ("세요", False, False),
        ("!", False, True),
        (" ", False, False),
        ("오늘", True, False),
        ("은", False, False),
        (" ", False, False),
        ("날씨", True, False),
        ("가", False, False),
        (" ", False, False),
        ("맑", True, False),
        ("고", False, False),
        (" ", False, False),
        ("기분", True, False),
        ("이", False, False),
        (" ", False, False),
        ("좋", True, False),
        ("은", False, False),
        (" ", False, False),
        ("날", True, False),
        ("입니다", True, False),
        (".", False, True),
        (" ", False, False),
        ("저", True, False),
        ("는", False, False),
        (" ", False, False),
        ("새로운", True, False),
        (" ", False, False),
        ("것", True, False),
        ("을", False, False),
        (" ", False, False),
        ("배우", True, False),
        ("는", False, False),
        (" ", False, False),
        ("것", True, False),
        ("을", False, False),
        (" ", False, False),
        ("좋아하", True, False),
        ("고", False, False),
        (",", False, False),
        (" ", False, False),
        ("특히", True, False),
        (" ", False, False),
        ("언어", True, False),
        (" ", False, False),
        ("공부", True, False),
        ("에", False, False),
        (" ", False, False),
        ("관심", True, False),
        ("이", False, False),
        (" ", False, False),
        ("많", True, False),
        ("습니다", False, False),
        (".", False, True),
        (" ", False, False),
        ("여러분", True, False),
        ("은", False, False),
        (" ", False, False),
        ("요즘", True, False),
        (" ", False, False),
        ("어떤", True, False),
        (" ", False, False),
        ("것", True, False),
        ("을", False, False),
        (" ", False, False),
        ("배우", True, False),
        ("고", False, False),
        (" ", False, False),
        ("계신가요", True, False),
        ("?", False, True),
        (" ", False, False),
        ("벌써", True, False),
        (" ", False, False),
        ("2024", False, False),
        ("년", True, False),
        ("입니다", True, False),
        (".", False, True),
    ]
    assert_tokens_equals(s, korean, expected)


@pytest.mark.skipif(not KoreanParser.is_supported(), reason="MeCab not available")
def test_carriage_returns_treated_as_reverse_p_character(korean):
    """
    Returns need to be marked with the backwards P for rendering etc.
    """
    s = "안녕하세요.\n지금입니다."

    expected = [
        ("안녕", True, False),
        ("하", False, False),
        ("세요", False, False),
        (".", False, True),
        ("¶", False, True),
        ("지금", True, False),
        ("입니다", True, False),
        (".", False, True),
    ]
    assert_tokens_equals(s, korean, expected)


@pytest.mark.skipif(not KoreanParser.is_supported(), reason="MeCab not available")
def test_readings():
    """
    Parser returns readings if they add value.
    """
    p = KoreanParser()

    assert p.get_reading("안녕하세요") is None
    assert p.get_reading("Hello") is None
