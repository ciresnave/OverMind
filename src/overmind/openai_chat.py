# SPDX-License-Identifier: MIT OR Apache-2.0
"""The handler (ARCHITECTURE-LAYERS-SPEC.md §1, §9 Phase 4): the OpenAI-shaped
chat wire format, and the only place that should know it.

Pure functions over plain data. This module imports nothing from overmind, so
the loop, the fork and the model client can all use it without a cycle.

⚠️ NOT YET THE SPEC'S `Handler.turn` INTERFACE. The loop still holds a
`ChatResult` and appends these messages itself; `mcp_tools.convert_tool` still
builds tool schemas.
"""

from __future__ import annotations

import json
import re
from typing import Any, Iterable, Mapping, Sequence

__all__ = [
    "tool_result_message", "parse_arguments", "call_signature", "normalise_for_echo",
    "request_payload", "first_choice", "detect_smuggled_tool_call",
]


def tool_result_message(call_id: str, name: str, content: str) -> dict[str, Any]:
    return {"role": "tool", "tool_call_id": call_id or "call_1",
            "name": name, "content": content}


def parse_arguments(raw: Any) -> dict[str, Any]:
    if isinstance(raw, Mapping):
        return dict(raw)
    if isinstance(raw, str):
        try:
            parsed = json.loads(raw or "{}")
            return parsed if isinstance(parsed, dict) else {}
        except json.JSONDecodeError:
            return {}
    return {}


def call_signature(call: Mapping[str, Any]) -> tuple[str, dict[str, Any], tuple[str, str]]:
    fn = call.get("function") or {}
    name = fn.get("name") or ""
    args = parse_arguments(fn.get("arguments"))
    return name, args, (name, json.dumps(args, sort_keys=True, default=str))


def normalise_for_echo(message: Mapping[str, Any]) -> dict[str, Any]:
    """Make an assistant message safe to send back.

    ⚠️ A tool-call message carries `content: null`. Four providers tolerate it;
    Cloudflare rejects it with "oneOf at '/' not met … Type mismatch of
    '/messages/0/content'", which names a schema path rather than the cause.
    """
    out: dict[str, Any] = {"role": message.get("role", "assistant"),
                           "content": message.get("content") or ""}
    if message.get("tool_calls"):
        out["tool_calls"] = message["tool_calls"]
    return out


def request_payload(model: str, messages: Sequence[Mapping[str, Any]], *,
                    tools: Sequence[Mapping[str, Any]] | None,
                    temperature: float, max_tokens: int) -> dict[str, Any]:
    """The body of one `/chat/completions` request."""
    payload: dict[str, Any] = {
        "model": model,
        "messages": [normalise_for_echo(m) if m.get("role") == "assistant" else dict(m)
                     for m in messages],
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    if tools:
        payload["tools"] = list(tools)
    return payload


def first_choice(body: Mapping[str, Any]) -> tuple[dict[str, Any], str | None] | None:
    """(message, finish_reason) of a response, or None when it has no choices."""
    choices = body.get("choices") or []
    if not choices:
        return None
    return dict(choices[0].get("message") or {}), choices[0].get("finish_reason")


# --------------------------------------------------------------------------- #
# The narration failure, detected rather than trusted
# --------------------------------------------------------------------------- #

_SMUGGLE = re.compile(
    r"""\{[^{}]*?["']?(?:name|function|tool(?:_name)?)["']?\s*[:=]\s*["']([A-Za-z_][\w.-]*)["']""",
    re.VERBOSE | re.DOTALL,
)


def detect_smuggled_tool_call(content: str, tool_names: Iterable[str]) -> list[str]:
    """Find tool-call-shaped JSON that a model wrote into its MESSAGE instead of
    emitting as a protocol tool call.

    ⚠️ This was the dominant failure: 4 of 5 local model failures (§8.2). It is a
    PROTOCOL failure to repair or re-prompt, never prose to interpret - and it is
    also never an authorisation to run anything. Detecting it must not become a
    second, softer path to an effect.
    """
    if not content:
        return []
    known = set(tool_names)
    return [m for m in _SMUGGLE.findall(content) if m in known]
