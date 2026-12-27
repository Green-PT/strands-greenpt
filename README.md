# GreenPT for Strands Agents

Use the Strands OpenAI model provider with GreenPT's EU Chat Completions API. The included Python factory keeps `GREENPT_API_KEY` separate from any default OpenAI key. The GreenPT team maintains this integration. We used AI assistance for development and testing.

The [standalone developer guide](GUIDE.md) works with the standard Strands dependency alone. For the reusable `greenpt_model` helper, install this directory with Python 3.11 or later.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install '.[test]'
.venv/bin/python -m unittest discover -s tests -v
```

Tests block network access and exercise streaming and complete responses for both models. Tested on Python 3.12 with Strands Agents 1.71.0 and OpenAI Python 3.76.1.

## Use the factory

```python
from strands import Agent
from strands_greenpt import greenpt_model

model = greenpt_model("glm-5.4", stream=True, params={"reasoning_effort": "low"})
agent = Agent(model=model)
```

The default model is `deepseek-v4.1-flash-1214`. Set `stream=False` for one complete response. Pass an explicit `api_key` only from a secret manager or let the helper read `GREENPT_API_KEY`.

To run the [example](examples/chat.py), provide an API credit key via `GREENPT_API_KEY`. This sends a **billable** request to GreenPT.

```bash
GREENPT_MODEL=glm-5.4 .venv/bin/python examples/chat.py
```
