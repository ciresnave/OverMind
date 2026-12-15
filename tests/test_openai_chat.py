# SPDX-License-Identifier: MIT OR Apache-2.0
"""`Handler.turn` over a model client: the neutral-to-wire translation."""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from overmind.agent import run_agent  # noqa: E402
from overmind.gate import Gate, GatedExecutor, Ledger  # noqa: E402
from overmind.openai_chat import Limits, OpenAIChatHandler  # noqa: E402
from overmind.providers import Response  # noqa: E402

SCHEMA = {"name": "ping", "description": "d", "parameters": {"type": "object", "properties": {}}}


class Client:
    def __init__(self, body):
        self.body = body
        self.calls = []

    def post(self, payload, **kw):
        self.calls.append((payload, kw))
        return Response(body=self.body, model="m", provider="p", latency_s=0.5, max_tokens=99)


class TestTurn(unittest.TestCase):
    BODY = {"choices": [{"message": {"content": "hi"}, "finish_reason": "stop"}],
            "usage": {"prompt_tokens": 3, "completion_tokens": 2}}

    def test_a_neutral_schema_reaches_the_wire_as_a_function_schema(self):
        client = Client(self.BODY)
        OpenAIChatHandler(client).turn([{"role": "user", "content": "x"}], [SCHEMA])
        payload = client.calls[0][0]
        self.assertEqual(payload["tools"], [{"type": "function", "function": SCHEMA}])
        # per-candidate fields are the model client's to add
        self.assertNotIn("model", payload)
        self.assertNotIn("max_tokens", payload)

    def test_the_turn_carries_the_reply_and_the_limits_reach_the_client(self):
        client = Client(self.BODY)
        turn = OpenAIChatHandler(client).turn([], limits=Limits(max_tokens=7, retries_on_429=0))
        self.assertEqual((turn.content, turn.tool_calls, turn.finish_reason, turn.max_tokens),
                         ("hi", [], "stop", 99))
        self.assertEqual(turn.usage.total_tokens, 5)
        kw = client.calls[0][1]
        self.assertEqual((kw["max_tokens"], kw["retries_on_429"]), (7, 0))
        self.assertFalse(kw["accept"]({"choices": []}))
        self.assertTrue(kw["accept"](self.BODY))

    def test_the_loop_refuses_a_schema_that_has_no_name(self):
        """An OpenAI-shaped schema would be invisible to the gate's offer check."""
        client = Client(self.BODY)
        executor = GatedExecutor(Gate([], ledger=Ledger()), {})
        with self.assertRaises(ValueError):
            run_agent(OpenAIChatHandler(client), executor,
                      [{"type": "function", "function": SCHEMA}], "go")
        self.assertEqual(client.calls, [])


if __name__ == "__main__":
    unittest.main()
