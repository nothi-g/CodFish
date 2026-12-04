import pytest
from codfish.parser import parse
from codfish.ast_nodes import dump
from codfish.errors import CodfishSyntaxError

def first(src):
    return dump(parse(src).statements[0])

def test_precedence():
    assert first("bubble 1 + 2 * 3") == (
        "(Bubble [(Binary '+' (Number 1) (Binary '*' (Number 2) (Number 3)))])"
    )

def test_parentheses():
    assert first("bubble (1 + 2) * 3") == (
        "(Bubble [(Binary '*' (Binary '+' (Number 1) (Number 2)) (Number 3))])"
    )

def test_left_associative():
    assert first("bubble 10 - 3 - 2") == (
        "(Bubble [(Binary '-' (Binary '-' (Number 10) (Number 3)) (Number 2))])"
    )

def test_multiple_bubble_values():
    assert len(parse('bubble 1, "a", alive').statements[0].values) == 3

def test_call_and_index():
    assert first("bubble depth(s)[0]") == (
        "(Bubble [(Index (Call (Name 'depth') [(Name 's')]) (Number 0))])"
    )

def test_missing_paren():
    with pytest.raises(CodfishSyntaxError):
        parse("bubble (1 + 2")
