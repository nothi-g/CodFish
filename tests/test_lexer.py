import pytest
from codfish.lexer import tokenize, TokenType
from codfish.errors import CodfishSyntaxError


def types(src):
    return [t.type for t in tokenize(src)]


def test_bubble_string():
    assert types('bubble "hi"') == [
        TokenType.BUBBLE, TokenType.STRING, TokenType.NEWLINE, TokenType.EOF
    ]


def test_comment_ignored():
    assert types("~~ seaweed\nfish x = 1") == [
        TokenType.FISH, TokenType.IDENT, TokenType.EQ, TokenType.NUMBER,
        TokenType.NEWLINE, TokenType.EOF,
    ]


def test_decimal_number():
    assert tokenize("3.14")[0].value == 3.14


def test_two_char_operators():
    assert types("a <= b")[1] == TokenType.LTE


def test_unterminated_string():
    with pytest.raises(CodfishSyntaxError):
        tokenize('"oops')