# SPDX-License-Identifier: MIT OR Apache-2.0
"""The handler (ARCHITECTURE-LAYERS-SPEC.md §1, §9 Phase 4): the OpenAI-shaped
chat wire format, and the only place that should know it.

The loop and the fork talk to `Handler.turn`; `OpenAIChatHandler` implements it
over a model client's `post` (providers.ProviderClient / RoutedClient), which
owns HTTP, quota and failover and knows nothing of the request's shape.

Tool schemas outside this module are wire-neutral: `{name, description,
parameters}`. `request_payload` is what turns them into OpenAI function schemas.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Any, Iterable, Mapping, Protocol, Sequence

from .providers import Usage

__all__ = [
    "Handler", "OpenAIChatHandler", "Turn", "Limits", "function_schema",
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


def function_schema(schema: Mapping[str, Any]) -> dict[str, Any]:
    """A neutral tool schema as an OpenAI function schema."""
    return {"type": "function", "function": dict(schema)}


def request_payload(messages: Sequence[Mapping[str, Any]], *,
                    tool_schemas: Sequence[Mapping[str, Any]] | None,
                    temperature: float) -> dict[str, Any]:
    """The body of one `/chat/completions` request, less `model` and
    `max_tokens`: those vary per candidate, so the model client adds them."""
    payload: dict[str, Any] = {
        "messages": [normalise_for_echo(m) if m.get("role") == "assistant" else dict(m)
                     for m in messages],
        "temperature": temperature,
    }
    if tool_schemas:
        payload["tools"] = [function_schema(s) for s in tool_schemas]
    return payload


def first_choice(body: Mapping[str, Any]) -> tuple[dict[str, Any], str | None] | None:
    """(message, finish_reason) of a response, or None when it has no choices."""
    choices = body.get("choices") or []
    if not choices:
        return None
    return dict(choices[0].get("message") or {}), choices[0].get("finish_reason")


# --------------------------------------------------------------------------- #
# Handler.turn
# --------------------------------------------------------------------------- #

@dataclass(frozen=True)
class Limits:
    """What one turn may spend. `None` leaves the model client's own setting."""
    max_tokens: int | None = None
    timeout: float | None = None
    temperature: float = 0.0
    retries_on_429: int = 2


@dataclass
class Turn:
    """One model reply: text (`content`), tool calls, finish reason, usage."""
    message: dict[str, Any]
    model: str
    provider: str
    latency_s: float
    usage: Usage = field(default_factory=Usage)
    #: Why generation stopped, as the provider reports it. ⚠️ "length" means the
    #: reply was CUT OFF, which is a different fact from having nothing to say.
    finish_reason: str | None = None
    raw: dict[str, Any] = field(default_factory=dict)
    #: The `max_tokens` VALUE THE REQUEST ACTUALLY CARRIED - not a guess or a
    #: recomputation. Recorded so a caller (the dispatch ledger) can see what
    #: budget a run got, not just whether it was enough.
    max_tokens: int = 0

    @property
    def truncated(self) -> bool:
        """⚠️ MEASURED THREE TIMES, on three different models, each time read as
        model incapacity: an output budget too small for a THINKING model is
        spent reasoning, and the reply arrives empty.

        gemini-3.6-flash returned 2-8 visible characters at max_tokens=160 and
        every rule scored VOID (§13). qwen3:8b at max_tokens=600 executed
        nothing and scored SILENT; at 2000, same schemas and same task, it
        completed. A budget problem and a refusal are indistinguishable in the
        content - and only `finish_reason` tells them apart.
        """
        return (self.finish_reason or "").lower() in ("length", "max_tokens", "max_output_tokens")

    @property
    def tool_calls(self) -> list[dict[str, Any]]:
        return list(self.message.get("tool_calls") or [])

    @property
    def content(self) -> str:
        return self.message.get("content") or ""


class Handler(Protocol):
    """What the loop needs from a model (spec §1). `tool_schemas` are neutral."""

    def turn(self, messages: Sequence[Mapping[str, Any]],
             tool_schemas: Sequence[Mapping[str, Any]] | None = None,
             limits: Limits = Limits()) -> Turn: ...


class OpenAIChatHandler:
    """`Handler` for OpenAI-shaped `/chat/completions`, over a model client."""

    def __init__(self, client: Any) -> None:
        self.client = client

    # for attributing a run that never reached a model
    @property
    def provider(self) -> Any:
        return getattr(self.client, "provider", None)

    @property
    def pinned_model(self) -> str | None:
        return getattr(self.client, "pinned_model", None)

    def turn(self, messages: Sequence[Mapping[str, Any]],
             tool_schemas: Sequence[Mapping[str, Any]] | None = None,
             limits: Limits = Limits()) -> Turn:
        response = self.client.post(
            request_payload(messages, tool_schemas=tool_schemas,
                            temperature=limits.temperature),
            accept=lambda body: first_choice(body) is not None,
            max_tokens=limits.max_tokens, timeout=limits.timeout,
            retries_on_429=limits.retries_on_429)
        choice = first_choice(response.body)
        assert choice is not None               # `post` returns only accepted bodies
        return Turn(message=choice[0], model=response.model, provider=response.provider,
                    latency_s=response.latency_s, usage=Usage.from_response(response.body),
                    finish_reason=choice[1], raw=response.body,
                    max_tokens=response.max_tokens)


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
