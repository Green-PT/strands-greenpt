# Use GreenPT with Strands Agents in Python

Strands can send Chat Completions requests to GreenPT using its built-in OpenAI provider. Set the base URL to `https://api.greenpt.ai/v1` for EU inference.

## Choose a model

| Model | Access |
| --- | --- |
| `deepseek-v4.1-flash-1214` | EU-only snapshot. Available with Pro Max or API credits. |
| `glm-5.4` | Requires an API credit key. |

Check the [model catalog](https://docs.greenpt.ai/models) for your key. Both models support `reasoning_effort="low"`. For [other reasoning levels](https://docs.greenpt.ai/reasoning), use a setting supported by the selected model.

## Configure Strands

Create a [GreenPT API key](https://account.greenpt.ai/api/keys). Use your secret manager to expose it as `GREENPT_API_KEY`. Keep it out of source control and logs.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install 'strands-agents[openai]==1.71.0'
```

Save the following code as `agent.py`. Running it sends one billable prompt to GreenPT. Strands includes the conversation context when sending subsequent turns.

```python
import os

from strands import Agent
from strands.models.openai import OpenAIModel

model = OpenAIModel(
    client_args={
        "base_url": "https://api.greenpt.ai/v1",
        "api_key": os.environ["GREENPT_API_KEY"],
        "timeout": 120.0,
    },
    model_id=os.getenv("GREENPT_MODEL", "deepseek-v4.1-flash-1214"),
    params={"reasoning_effort": "low"},
)
agent = Agent(model=model, callback_handler=None)
print(agent("Give one tip for a clear phone greeting."))
```

```bash
.venv/bin/python agent.py
```

To select GLM for a run, use `GREENPT_MODEL=glm-5.4 .venv/bin/python agent.py`. If authentication fails, check that this process has the GreenPT secret and that the selected model appears in the EU catalog for that key. For rate limits, wait for the interval in the response's `Retry-After` header.
