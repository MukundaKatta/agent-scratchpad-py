"""Tests for agent-scratchpad."""

from __future__ import annotations

import pytest

from agent_scratchpad import Scratchpad

# ---------------------------------------------------------------------------
# Construction
# ---------------------------------------------------------------------------


def test_empty_init():
    pad = Scratchpad()
    assert len(pad) == 0


def test_init_with_dict():
    pad = Scratchpad({"a": "1", "b": "2"})
    assert pad["a"] == "1"
    assert pad["b"] == "2"


def test_init_preserves_order():
    pad = Scratchpad({"x": "1", "y": "2", "z": "3"})
    assert pad.keys() == ["x", "y", "z"]


# ---------------------------------------------------------------------------
# Set / Get / Delete
# ---------------------------------------------------------------------------


def test_setitem_getitem():
    pad = Scratchpad()
    pad["key"] = "value"
    assert pad["key"] == "value"


def test_overwrite():
    pad = Scratchpad()
    pad["key"] = "first"
    pad["key"] = "second"
    assert pad["key"] == "second"
    assert len(pad) == 1


def test_delitem():
    pad = Scratchpad()
    pad["k"] = "v"
    del pad["k"]
    assert "k" not in pad
    assert len(pad) == 0


def test_delitem_missing_raises():
    pad = Scratchpad()
    with pytest.raises(KeyError):
        del pad["nope"]


def test_getitem_missing_raises():
    pad = Scratchpad()
    with pytest.raises(KeyError):
        _ = pad["nope"]


def test_get_returns_value():
    pad = Scratchpad({"k": "v"})
    assert pad.get("k") == "v"


def test_get_returns_none_for_missing():
    pad = Scratchpad()
    assert pad.get("missing") is None


def test_get_returns_default():
    pad = Scratchpad()
    assert pad.get("missing", "fallback") == "fallback"


def test_contains_true():
    pad = Scratchpad({"k": "v"})
    assert "k" in pad


def test_contains_false():
    pad = Scratchpad()
    assert "nope" not in pad


# ---------------------------------------------------------------------------
# Type validation
# ---------------------------------------------------------------------------


def test_non_string_key_raises():
    pad = Scratchpad()
    with pytest.raises(TypeError, match="Key must be a str"):
        pad[123] = "v"  # type: ignore[index]


def test_non_string_value_raises():
    pad = Scratchpad()
    with pytest.raises(TypeError, match="Value must be a str"):
        pad["k"] = 99  # type: ignore[assignment]


# ---------------------------------------------------------------------------
# keys / values / items
# ---------------------------------------------------------------------------


def test_keys_insertion_order():
    pad = Scratchpad()
    pad["z"] = "1"
    pad["a"] = "2"
    pad["m"] = "3"
    assert pad.keys() == ["z", "a", "m"]


def test_values():
    pad = Scratchpad({"a": "1", "b": "2"})
    assert pad.values() == ["1", "2"]


def test_items():
    pad = Scratchpad({"a": "1", "b": "2"})
    assert pad.items() == [("a", "1"), ("b", "2")]


def test_iter():
    pad = Scratchpad({"a": "1", "b": "2"})
    assert list(pad) == ["a", "b"]


def test_len():
    pad = Scratchpad()
    assert len(pad) == 0
    pad["a"] = "1"
    assert len(pad) == 1
    pad["b"] = "2"
    assert len(pad) == 2


# ---------------------------------------------------------------------------
# clear / update / pop
# ---------------------------------------------------------------------------


def test_clear():
    pad = Scratchpad({"a": "1", "b": "2"})
    pad.clear()
    assert len(pad) == 0


def test_update():
    pad = Scratchpad({"a": "1"})
    pad.update({"b": "2", "a": "updated"})
    assert pad["b"] == "2"
    assert pad["a"] == "updated"


def test_pop_existing():
    pad = Scratchpad({"k": "v"})
    val = pad.pop("k")
    assert val == "v"
    assert "k" not in pad


def test_pop_missing_raises():
    pad = Scratchpad()
    with pytest.raises(KeyError):
        pad.pop("nope")


def test_pop_missing_default():
    pad = Scratchpad()
    assert pad.pop("nope", "default") == "default"


# ---------------------------------------------------------------------------
# render — basic
# ---------------------------------------------------------------------------


def test_render_empty():
    pad = Scratchpad()
    assert pad.render() == ""


def test_render_single_entry():
    pad = Scratchpad({"name": "Alice"})
    assert pad.render() == "name: Alice"


def test_render_multiple_entries():
    pad = Scratchpad({"a": "1", "b": "2"})
    result = pad.render()
    assert "a: 1" in result
    assert "b: 2" in result


def test_render_newline_separator():
    pad = Scratchpad({"a": "1", "b": "2"})
    lines = pad.render().split("\n")
    assert len(lines) == 2


def test_render_custom_separator():
    pad = Scratchpad({"a": "1", "b": "2"})
    result = pad.render(separator=" | ")
    assert "a: 1 | b: 2" == result


def test_render_custom_key_value_sep():
    pad = Scratchpad({"key": "val"})
    assert pad.render(key_value_sep=" = ") == "key = val"


# ---------------------------------------------------------------------------
# render — keys filter
# ---------------------------------------------------------------------------


def test_render_subset_keys():
    pad = Scratchpad({"a": "1", "b": "2", "c": "3"})
    result = pad.render(keys=["a", "c"])
    assert "a: 1" in result
    assert "c: 3" in result
    assert "b" not in result


def test_render_keys_order_respected():
    pad = Scratchpad({"a": "1", "b": "2", "c": "3"})
    result = pad.render(keys=["c", "a"])
    assert result.index("c") < result.index("a")


def test_render_unknown_keys_skipped():
    pad = Scratchpad({"a": "1"})
    result = pad.render(keys=["a", "missing"])
    assert "a: 1" in result
    assert "missing" not in result


def test_render_empty_keys_list():
    pad = Scratchpad({"a": "1"})
    assert pad.render(keys=[]) == ""


# ---------------------------------------------------------------------------
# render — max_chars
# ---------------------------------------------------------------------------


def test_render_max_chars_no_trim():
    pad = Scratchpad({"k": "v"})
    result = pad.render(max_chars=100)
    assert result == "k: v"


def test_render_max_chars_trims_oldest():
    pad = Scratchpad({"a": "first", "b": "second"})
    # "a: first\nb: second" is 18 chars; restrict to keep only last entry
    result = pad.render(max_chars=9)  # "b: second" = 9 chars
    assert "b: second" in result
    assert "a: first" not in result


def test_render_max_chars_too_small_returns_empty():
    pad = Scratchpad({"key": "value"})
    result = pad.render(max_chars=2)  # shorter than any entry
    assert result == ""


# ---------------------------------------------------------------------------
# render — max_tokens
# ---------------------------------------------------------------------------


def test_render_max_tokens_no_trim():
    pad = Scratchpad({"k": "v"})
    result = pad.render(max_tokens=100)
    assert result == "k: v"


def test_render_max_tokens_applied():
    pad = Scratchpad({"long_key": "x" * 100, "short": "hi"})
    # Force trimming the first (long) entry
    result = pad.render(max_tokens=10)  # 10 * 4 = 40 chars
    assert "short: hi" in result


# ---------------------------------------------------------------------------
# char_count / token_estimate
# ---------------------------------------------------------------------------


def test_char_count_empty():
    pad = Scratchpad()
    assert pad.char_count() == 0


def test_char_count():
    pad = Scratchpad({"ab": "cd"})
    # "ab" (2) + ": " (2) + "cd" (2) = 6
    assert pad.char_count() == 6


def test_char_count_subset_keys():
    pad = Scratchpad({"a": "1", "bb": "22"})
    # Only "a" key: "a" (1) + ": " (2) + "1" (1) = 4
    assert pad.char_count(keys=["a"]) == 4


def test_token_estimate():
    pad = Scratchpad({"a": "b"})
    # "a: b" = 4 chars → 1 token
    assert pad.token_estimate() == 1


def test_token_estimate_zero_for_empty():
    pad = Scratchpad()
    assert pad.token_estimate() == 0


# ---------------------------------------------------------------------------
# to_dict / from_dict
# ---------------------------------------------------------------------------


def test_to_dict():
    pad = Scratchpad({"a": "1", "b": "2"})
    d = pad.to_dict()
    assert d == {"a": "1", "b": "2"}
    assert isinstance(d, dict)


def test_to_dict_is_copy():
    pad = Scratchpad({"k": "v"})
    d = pad.to_dict()
    d["k"] = "changed"
    assert pad["k"] == "v"


def test_from_dict():
    pad = Scratchpad.from_dict({"x": "1", "y": "2"})
    assert pad["x"] == "1"
    assert pad["y"] == "2"


def test_roundtrip():
    original = Scratchpad({"a": "hello", "b": "world"})
    restored = Scratchpad.from_dict(original.to_dict())
    assert restored.to_dict() == original.to_dict()


# ---------------------------------------------------------------------------
# repr
# ---------------------------------------------------------------------------


def test_repr_contains_data():
    pad = Scratchpad({"k": "v"})
    r = repr(pad)
    assert "k" in r
    assert "v" in r


# ---------------------------------------------------------------------------
# equality
# ---------------------------------------------------------------------------


def test_eq_same_entries():
    assert Scratchpad({"a": "1", "b": "2"}) == Scratchpad({"a": "1", "b": "2"})


def test_eq_order_sensitive():
    assert Scratchpad({"a": "1", "b": "2"}) != Scratchpad({"b": "2", "a": "1"})


def test_eq_different_values():
    assert Scratchpad({"a": "1"}) != Scratchpad({"a": "2"})


def test_eq_non_scratchpad():
    assert Scratchpad({"a": "1"}) != {"a": "1"}


def test_roundtrip_equality():
    original = Scratchpad({"a": "hello", "b": "world"})
    assert Scratchpad.from_dict(original.to_dict()) == original


def test_unhashable():
    pad = Scratchpad({"a": "1"})
    with pytest.raises(TypeError):
        hash(pad)


# ---------------------------------------------------------------------------
# render — keys filter combined with caps
# ---------------------------------------------------------------------------


def test_render_keys_with_max_chars_trims_oldest_in_subset():
    pad = Scratchpad({"a": "1", "b": "2", "c": "3"})
    # Subset rendered in given order: "c: 3\na: 1" (9 chars); cap keeps last only.
    result = pad.render(keys=["c", "a"], max_chars=4)
    assert result == "a: 1"


# ---------------------------------------------------------------------------
# update — reordering semantics
# ---------------------------------------------------------------------------


def test_update_moves_existing_key_to_end():
    pad = Scratchpad({"a": "1", "b": "2"})
    pad.update({"a": "updated"})
    # Re-setting "a" moves it to the end (last-write ordering).
    assert pad.keys() == ["b", "a"]
