"""agent-scratchpad: key-value working memory for LLM agent turns.

Agents often need to carry facts, partial results, and context between
steps without bloating the full message history.  A scratchpad is a
small dict with prompt-ready rendering and optional token/char caps.

Quick start::

    from agent_scratchpad import Scratchpad

    pad = Scratchpad()
    pad["user_name"] = "Alice"
    pad["task"] = "Research quantum computing"

    # Dict-like interface
    pad.get("user_name")          # "Alice"
    pad.get("missing", "default") # "default"
    "task" in pad                 # True
    del pad["task"]

    # Render for inclusion in a prompt
    text = pad.render()
    text = pad.render(max_chars=200)
    text = pad.render(max_tokens=500)  # chars/4 approximation

    # Persistence
    data = pad.to_dict()
    pad2 = Scratchpad.from_dict(data)
"""

from .core import Scratchpad

__all__ = ["Scratchpad"]
__version__ = "0.1.0"
