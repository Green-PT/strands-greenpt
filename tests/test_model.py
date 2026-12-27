"""Network-free smoke tests against the installed framework and real HTTP client."""
import json
import os
import unittest
from unittest.mock import patch

import httpx2 as httpx

MODELS = ("deepseek-v4.1-flash-1214", "glm-5.4")
URL = "https://api.greenpt.ai/v1/chat/completions"


async def reply(transport, request):
    assert str(request.url) == URL
    assert request.method == "POST"
    payload = json.loads(request.content)
    assert request.headers["Authorization"] == "Bearer test-only"
    assert payload["messages"][-1]["role"] == "user"
    base = {"id": "test", "created": 1234, "model": payload["model"]}
    usage = {"prompt_tokens": 4, "completion_tokens": 1, "total_tokens": 5}
    message = {"role": "assistant", "content": "Ready"}
    if not payload.get("stream"):
        return httpx.Response(200, json={
            **base, "object": "chat.completion", "usage": usage,
            "choices": [{"index": 0, "message": message, "finish_reason": "stop"}],
        })
    base["object"] = "chat.completion.chunk"
    chunks = [
        {**base, "choices": [{"index": 0, "delta": message, "finish_reason": None}]},
        {**base, "choices": [{"index": 0, "delta": {}, "finish_reason": "stop"}]},
        {**base, "choices": [], "usage": usage},
    ]
    text = "".join(f"data: {json.dumps(item)}\n\n" for item in chunks) + "data: [DONE]\n\n"
    return httpx.Response(200, content=text, headers={"Content-Type": "text/event-stream"})


class TestGreenPTModel(unittest.TestCase):
    def setUp(self):
        for target in ("socket.socket.connect", "socket.socket.connect_ex", "socket.getaddrinfo"):
            guard = patch(target, side_effect=AssertionError("Network disabled"))
            guard.start()
            self.addCleanup(guard.stop)

    def test_key_scope(self):
        from strands_greenpt import greenpt_model
        with patch.dict(os.environ, {"OPENAI_API_KEY": "unused"}, clear=True):
            with self.assertRaises(ValueError):
                greenpt_model()

    def test_agent(self):
        from strands import Agent
        from strands_greenpt import greenpt_model

        for model_id in MODELS:
            for stream in (False, True):
                with self.subTest(model=model_id, stream=stream), patch.object(httpx.AsyncHTTPTransport, "handle_async_request", autospec=True, side_effect=reply) as route:
                    with patch.dict(os.environ, GREENPT_API_KEY="test-only"):
                        model = greenpt_model(model_id, stream=stream, params={"reasoning_effort": "low"})
                        result = Agent(model=model, callback_handler=None)("Hello")
                    self.assertEqual(str(result).strip(), "Ready")
                    self.assertEqual(route.call_count, 1)
                    body = json.loads(route.call_args.args[1].content)
                    self.assertEqual(body["model"], model_id)
                    self.assertEqual(body.get("stream", False), stream)
                    self.assertEqual(body["reasoning_effort"], "low")

    def test_published_snippet(self):
        import io
        from contextlib import redirect_stdout
        from pathlib import Path

        guide = (Path(__file__).parents[1] / "GUIDE.md").read_text()
        snippet = guide.split("```python\n", 1)[1].split("\n```", 1)[0]
        for model in MODELS:
            with patch.object(httpx.AsyncHTTPTransport, "handle_async_request", autospec=True, side_effect=reply) as route:
                with patch.dict(os.environ, GREENPT_API_KEY="test-only", GREENPT_MODEL=model):
                    output = io.StringIO()
                    with redirect_stdout(output):
                        exec(compile(snippet, "GUIDE.md", "exec"), {})
                    self.assertEqual(output.getvalue().strip(), "Ready")
                    self.assertEqual(json.loads(route.call_args.args[1].content)["model"], model)
