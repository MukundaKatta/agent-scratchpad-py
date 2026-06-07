"""Key-value working memory for LLM agent turns.

A :class:`Scratchpad` is an insertion-ordered mapping of string keys to
string values.  It is designed to be rendered into a compact prompt section
so an agent can carry context between reasoning steps without inflating the
full message history.

Rendering
---------
:meth:`Scratchpad.render` produces a ``key: value`` format suitable for
embedding in a system or user message.  Optional caps on characters or
tokens (chars ÷ 4 approximation) trim the least-recently-set entries when
the budget is tight.
"""

from __future__ import annotations

from collections import OrderedDict
from collections.abc import Iterator
from typing import Any


class Scratchpad:
    """Ordered key-value working memory for an agent turn.

    Keys and values are strings.  Insertion order is preserved.  The pad
    supports a dict-like interface and can serialise to / from a plain
    ``dict`` for JSON persistence.

    Args:
        initial: Optional mapping to pre-populate the scratchpad.

    Example::

        pad = Scratchpad({"user": "Alice"})
        pad["task"] = "summarise docs"
        print(pad.render())
        # user: Alice
        # task: summarise docs
    """

    def __init__(self, initial: dict[str, str] | None = None) -> None:
        self._store: OrderedDict[str, str] = OrderedDict()
        if initial:
            for k, v in initial.items():
                self[k] = v

    # ------------------------------------------------------------------
    # Dict-like interface
    # ------------------------------------------------------------------

    def __setitem__(self, key: str, value: str) -> None:
        if not isinstance(key, str):
            raise TypeError(f"Key must be a str, got {type(key).__name__!r}")
        if not isinstance(value, str):
            raise TypeError(f"Value must be a str, got {type(value).__name__!r}")
        # Move to end to preserve last-write ordering
        self._store[key] = value
        self._store.move_to_end(key)

    def __getitem__(self, key: str) -> str:
        return self._store[key]

    def __delitem__(self, key: str) -> None:
        del self._store[key]

    def __contains__(self, key: object) -> bool:
        return key in self._store

    def __len__(self) -> int:
        return len(self._store)

    def __iter__(self) -> Iterator[str]:
        return iter(self._store)

    def __repr__(self) -> str:
        return f"Scratchpad({dict(self._store)!r})"

    def __eq__(self, other: object) -> bool:
        """Two scratchpads are equal when their entries and order match."""
        if not isinstance(other, Scratchpad):
            return NotImplemented
        return list(self._store.items()) == list(other._store.items())

    # Mutable container: equal-by-value entries make instances unhashable,
    # mirroring ``dict``/``list`` semantics.
    __hash__ = None

    def get(self, key: str, default: str | None = None) -> str | None:
        """Return the value for *key*, or *default* if absent.

        Args:
            key: Lookup key.
            default: Value returned when *key* is not present.

        Returns:
            The stored string, or *default*.
        """
        return self._store.get(key, default)

    def keys(self) -> list[str]:
        """Return all keys in insertion order."""
        return list(self._store.keys())

    def values(self) -> list[str]:
        """Return all values in insertion order."""
        return list(self._store.values())

    def items(self) -> list[tuple[str, str]]:
        """Return ``(key, value)`` pairs in insertion order."""
        return list(self._store.items())

    def clear(self) -> None:
        """Remove all entries."""
        self._store.clear()

    def update(self, mapping: dict[str, str]) -> None:
        """Merge *mapping* into the scratchpad, updating existing keys.

        Args:
            mapping: Key-value pairs to add or overwrite.
        """
        for k, v in mapping.items():
            self[k] = v

    def pop(self, key: str, *args: Any) -> str:
        """Remove *key* and return its value.

        Args:
            key: Key to remove.
            *args: Optional default value (same semantics as ``dict.pop``).

        Returns:
            The removed value, or the default if *key* was absent.

        Raises:
            KeyError: If *key* is absent and no default was provided.
        """
        return self._store.pop(key, *args)

    # ------------------------------------------------------------------
    # Rendering
    # ------------------------------------------------------------------

    def render(
        self,
        *,
        keys: list[str] | None = None,
        max_chars: int | None = None,
        max_tokens: int | None = None,
        separator: str = "\n",
        key_value_sep: str = ": ",
    ) -> str:
        """Render the scratchpad as a ``key: value`` string.

        Args:
            keys: If provided, include only these keys (in the given order).
                Unknown keys are silently skipped.
            max_chars: Maximum character length of the output.  Entries are
                dropped from the *beginning* (oldest) until the cap is met.
            max_tokens: Approximate token cap (characters ÷ 4).  Converted
                to a character cap and applied alongside *max_chars*.
            separator: String between entries (default ``"\\n"``).
            key_value_sep: String between key and value (default ``": "``).

        Returns:
            Rendered string.  Empty string when the scratchpad is empty or
            all entries were trimmed to meet the cap.
        """
        source = (
            [(k, self._store[k]) for k in keys if k in self._store]
            if keys is not None
            else list(self._store.items())
        )

        if not source:
            return ""

        lines = [f"{k}{key_value_sep}{v}" for k, v in source]

        # Resolve char cap
        char_cap: int | None = max_chars
        if max_tokens is not None:
            token_cap_chars = max_tokens * 4
            char_cap = token_cap_chars if char_cap is None else min(char_cap, token_cap_chars)

        if char_cap is None:
            return separator.join(lines)

        # Trim from the front (oldest entries first) until output fits
        while lines:
            candidate = separator.join(lines)
            if len(candidate) <= char_cap:
                return candidate
            lines.pop(0)

        return ""

    def char_count(self, *, keys: list[str] | None = None) -> int:
        """Return the rendered character count (without separator overhead).

        Args:
            keys: Subset of keys to count.  Defaults to all keys.

        Returns:
            Total characters of all ``key: value`` pairs.
        """
        source = (
            [(k, self._store[k]) for k in keys if k in self._store]
            if keys is not None
            else list(self._store.items())
        )
        return sum(len(k) + 2 + len(v) for k, v in source)

    def token_estimate(self, *, keys: list[str] | None = None) -> int:
        """Approximate token count for included entries (chars ÷ 4).

        Args:
            keys: Subset of keys to count.  Defaults to all keys.

        Returns:
            Estimated token count (integer, minimum 0).
        """
        return max(0, self.char_count(keys=keys) // 4)

    # ------------------------------------------------------------------
    # Persistence
    # ------------------------------------------------------------------

    def to_dict(self) -> dict[str, str]:
        """Serialise to a plain ``dict`` (insertion-order preserved).

        Returns:
            ``dict[str, str]``.
        """
        return dict(self._store)

    @classmethod
    def from_dict(cls, data: dict[str, str]) -> Scratchpad:
        """Restore a :class:`Scratchpad` from a plain ``dict``.

        Args:
            data: Mapping previously produced by :meth:`to_dict`.

        Returns:
            New :class:`Scratchpad` with the same entries.
        """
        return cls(data)
