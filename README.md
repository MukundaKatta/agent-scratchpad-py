# agent-scratchpad

Key-value working memory for LLM agent turns.

Agents often need to carry facts, partial results, and context between steps without bloating the full message history. A scratchpad is a small ordered dict with prompt-ready rendering and optional token/char caps.

## Install

```bash
pip install agent-scratchpad
```

## Quick start

```python
from agent_scratchpad import Scratchpad

pad = Scratchpad()
pad["user_name"] = "Alice"
pad["task"] = "Research quantum computing"

# Dict-like interface
pad.get("user_name")           # "Alice"
pad.get("missing", "default")  # "default"
"task" in pad                  # True
del pad["task"]

# Render for inclusion in a prompt
text = pad.render()
text = pad.render(max_chars=200)
text = pad.render(max_tokens=500)   # chars/4 approximation

# Subset keys
text = pad.render(keys=["user_name"])

# Custom separators
text = pad.render(separator=" | ", key_value_sep=" = ")

# Persistence
data = pad.to_dict()
pad2 = Scratchpad.from_dict(data)
```

## Rendering

`render()` produces `key: value` lines joined by `\n` by default. Entries are trimmed from the **oldest** end when a char or token cap is exceeded.

| Parameter | Default | Description |
|---|---|---|
| `keys` | all | Include only these keys (in given order) |
| `max_chars` | None | Max character length; trims oldest first |
| `max_tokens` | None | Approx token cap (chars ÷ 4); converted to char cap |
| `separator` | `"\n"` | String between entries |
| `key_value_sep` | `": "` | String between key and value |

## Size helpers

```python
pad.char_count()             # total chars across all key: value pairs
pad.char_count(keys=["k"])   # subset
pad.token_estimate()         # char_count() // 4
```

## License

MIT
