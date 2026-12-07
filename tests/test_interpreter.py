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

def test_fish_and_assign():
    assert out("fish a = 1\na = a + 1\nbubble a") == ["2"]

def test_pond_scope_hides_fish():
    with pytest.raises(CodfishRuntimeError):
        out("pond {\n fish x = 1\n}\nbubble x")

def test_release_into_ocean():
    assert out("pond {\n fish x = 1\n release x into ocean\n}\nbubble x") == ["1"]

def test_eats():
    assert out("fish a = 5\nfish b = 3\na eats b\nbubble a") == ["8"]

def test_eaten_fish_is_gone():
    with pytest.raises(CodfishRuntimeError):
        out("fish a = 5\nfish b = 3\na eats b\n bubble b")

def test_grow_shrink():
    assert out("fish a = 5\ngrow a by 3\nshrink a\nbubble a") == ["7"]

def test_if_else():
    assert out('hungry 1 > 2 {\n bubble "a"\n} full {\n bubble "b"\n}') == ["b"]


def test_else_if():
    src = "fish x = 5\nhungry x < 3 {\n bubble 1\n} full hungry x < 10 {\n bubble 2\n} full {\n bubble 3\n}"
    assert out(src) == ["2"]


def test_tide():
    assert out("tide 3 times {\n bubble 1\n}") == ["1", "1", "1"]


def test_current_and_surface():
    src = "fish i = 0\ncurrent alive {\n grow i\n hungry i == 3 {\n surface\n }\n}\nbubble i"
    assert out(src) == ["3"]


def test_swim_with_dart():
    src = "swim f in [1, 2, 3] {\n hungry f == 2 {\n dart\n }\n bubble f\n}"
    assert out(src) == ["1", "3"]


def test_infinite_loop_guard():
    with pytest.raises(CodfishRuntimeError):
        out("current alive {\n}")