import pytest
from codfish.interpreter import run_source
from codfish.errors import CodfishRuntimeError

def out(src):
    lines = []
    run_source(src, on_print=lines.append)
    return lines

def test_precedence():
    assert out("bubble 1 + 2 * 3") == ["7"]

def test_multiple_values():
    assert out('bubble 1, "a", alive, plankton') == ["1 a alive plankton"]

def test_string_concat():
    assert out('bubble "sea" + "weed"') == ["seaweed"]

def test_division():
    assert out("bubble 10 / 4, 10 / 5") == ["2.5 2"]

def test_truthiness():
    assert out("bubble not 0, not 1") == ["alive dead"]

def test_index():
    assert out("bubble [10, 20, 30][1]") == ["20"]

def test_unknown_fish():
    with pytest.raises(CodfishRuntimeError):
        out("bubble trout")

def test_divide_by_zero():
    with pytest.raises(CodfishRuntimeError):
        out("bubble 1 / 0")