"""Run one Strands agent turn with GreenPT."""
import os

from strands import Agent
from strands_greenpt import DEFAULT_MODEL, greenpt_model

if __name__ == "__main__":
    model = greenpt_model(os.getenv("GREENPT_MODEL", DEFAULT_MODEL), params={"reasoning_effort": "low"})
    agent = Agent(model=model, callback_handler=None)
    print(agent("Give one tip for a clear phone greeting."))
