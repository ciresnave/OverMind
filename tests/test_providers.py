# SPDX-License-Identifier: MIT OR Apache-2.0
"""Tests for the provider client.

Each test names the measurement it protects (MEASUREMENTS.md §12, §12.1, §12.2).
No network: the transport is injected.
"""

from __future__ import annotations

import os
import sys
import unittest
import urllib.error

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from overmind.openai_chat import normalise_for_echo  # noqa: E402
from overmind.providers import (  # noqa: E402
    DEFAULT_MAX_TOKENS, DEFAULT_TIMEOUT_S, PROVIDERS, NoUsableModel, Provider,
    ProviderClient, RateLimited, Usage, canonical_model,
    resolve_max_tokens, resolve_timeout, select_models,
)
from overmind.openai_chat import Limits, OpenAIChatHandler  # noqa: E402


_TOKEN_PATCH = None


def chat(client, messages, **limits):
    """One handler turn over a model client."""
    return OpenAIChatHandler(client).turn(messages, limits=Limits(**limits))


def setUpModule():
    """Dummy provider tokens. The real ones live in the with-secret vault and a
    hosted `ProviderClient` refuses to build a request without one, so tests
    that drive a provider through an injected transport need a placeholder.
    No real secret is read or sent."""
    global _TOKEN_PATCH
    from unittest import mock
    from overmind.providers import PROVIDERS as _P
    names = {p.secret_name for k, p in _P.items() if k != "ollama"} | {"NOPE"}
    _TOKEN_PATCH = mock.patch.dict(os.environ, {n: "dummy-not-a-secret" for n in names})
    _TOKEN_PATCH.start()


def tearDownModule():
    _TOKEN_PATCH.stop()


def http_error(code: int, body: str = "{}") -> urllib.error.HTTPError:
    import io
    return urllib.error.HTTPError("http://x", code, "err", {}, io.BytesIO(body.encode()))


class FakeTransport:
    """Scripted responses keyed by (path-suffix, model)."""

    def __init__(self, responses):
        self.responses = responses
        self.calls: list[dict] = []

    def __call__(self, url, payload, headers, timeout):
        self.calls.append({"url": url, "payload": payload, "headers": dict(headers),
                           "timeout": timeout})
        key = "models" if url.endswith("/models") else (payload or {}).get("model")
        outcome = self.responses.get(key)
        if outcome is None:
            raise http_error(404, '{"detail":"Not found for account"}')
        if isinstance(outcome, Exception):
            raise outcome
        return 200, outcome


def chat_body(text="hi", tool_calls=None):
    msg = {"role": "assistant", "content": text}
    if tool_calls is not None:
        msg["content"] = None            # ⚠️ what a real API returns on a tool call
        msg["tool_calls"] = tool_calls
    return {"choices": [{"message": msg}]}


class TestEchoNormalisation(unittest.TestCase):
    """§12.2 - the assistant message an API hands you is not always a valid
    message to hand back. Cloudflare rejects `content: null`; four providers
    tolerate it, which is why a verbatim echo survives four integrations."""

    def test_null_content_becomes_empty_string(self):
        msg = {"role": "assistant", "content": None,
               "tool_calls": [{"id": "1", "function": {"name": "f", "arguments": "{}"}}]}
        out = normalise_for_echo(msg)
        self.assertEqual(out["content"], "")
        self.assertEqual(out["tool_calls"], msg["tool_calls"])

    def test_missing_content_key_becomes_empty_string(self):
        self.assertEqual(normalise_for_echo({"role": "assistant"})["content"], "")

    def test_real_content_is_preserved(self):
        self.assertEqual(normalise_for_echo({"role": "assistant", "content": "x"})["content"], "x")

    def test_no_tool_calls_key_when_absent(self):
        self.assertNotIn("tool_calls", normalise_for_echo({"role": "assistant", "content": "x"}))

    def test_client_normalises_echoed_assistant_messages(self):
        prov = Provider(key="strict", base_url="http://x", secret_name="NOPE",
                        fallback_models=("m1",), models_path=None,
                        strict_message_schema=True)
        t = FakeTransport({"m1": chat_body("done")})
        client = ProviderClient(prov, opener=t)
        chat(client, [{"role": "user", "content": "hi"},
                     {"role": "assistant", "content": None,
                      "tool_calls": [{"id": "1", "function": {"name": "f", "arguments": "{}"}}]},
                     {"role": "tool", "tool_call_id": "1", "name": "f", "content": "r"}])
        sent = t.calls[-1]["payload"]["messages"]
        self.assertEqual(sent[1]["content"], "", "content:null was echoed back verbatim")


class TestMistralAndHuggingFace(unittest.TestCase):
    """§12 continued, 2026-09-17: two more free-tier providers, measured live
    (verified separately, outside the suite - no network here) before wiring.

    ⚠️ NOT EVERY MODEL ON A PAID PROVIDER'S ROSTER IS FREE. `codestral-latest`
    and `mistral-code-latest` answered every call measured; `mistral-medium-
    latest` and `mistral-small-latest` 429'd on every call in the same run,
    including after a pause - a per-model gate, not a transient limit. The
    control below is what proves `prefer` encodes that: a roster carrying
    BOTH classes must pick a known-free model first."""

    def test_mistral_prefers_the_known_free_models(self):
        roster = ["mistral-medium-latest", "mistral-small-latest",
                  "codestral-latest", "mistral-code-latest"]
        picked = select_models(roster, PROVIDERS["mistral"].prefer)
        self.assertEqual(picked[0], "codestral-latest")
        self.assertNotIn("mistral-medium-latest", picked[:2])

    def test_huggingface_prefers_coder_models(self):
        roster = ["deepseek-ai/DeepSeek-R1", "meta-llama/Llama-3.1-8B",
                  "Qwen/Qwen3-Coder-480B-A35B-Instruct", "deepseek-ai/DeepSeek-V3.2"]
        picked = select_models(roster, PROVIDERS["huggingface"].prefer)
        self.assertEqual(picked[0], "Qwen/Qwen3-Coder-480B-A35B-Instruct")

    def test_the_secret_names_are_distinct_from_every_other_provider(self):
        names = [p.secret_name for p in PROVIDERS.values()]
        self.assertEqual(len(names), len(set(names)), "a shared secret name would use one key for two providers")

    def test_mistral_and_huggingface_are_registered(self):
        for key, base in (("mistral", "https://api.mistral.ai/v1"),
                          ("huggingface", "https://router.huggingface.co/v1")):
            self.assertEqual(PROVIDERS[key].base_url, base)
            self.assertTrue(PROVIDERS[key].fallback_models,
                            f"{key} needs a fallback for when the roster read fails")


class TestModelSelection(unittest.TestCase):
    """§12.1 - a roster is not a statement of what you may call, and not every
    id on it is a chat model."""

    def test_non_chat_models_are_excluded(self):
        roster = ["nvidia/llama-3.1-nemoguard-8b-content-safety",
                  "nvidia/nv-embedqa-mistral-7b-v2",
                  "meta/llama-3.1-8b-instruct"]
        picked = select_models(roster, ("llama-3.1",))
        self.assertEqual(picked, ["meta/llama-3.1-8b-instruct"])

    def test_preference_order_is_respected(self):
        roster = ["b-model", "a-model"]
        self.assertEqual(select_models(roster, ("a-", "b-"))[0], "a-model")

    def test_returns_several_candidates_not_one(self):
        """⚠️ A naive single pick fails ~4 times in 5 on NVIDIA."""
        roster = [f"m{i}-instruct" for i in range(6)]
        self.assertGreater(len(select_models(roster, ("m",), limit=4)), 1)

    def test_unpreferred_models_still_offered_as_fallback(self):
        self.assertEqual(select_models(["zzz"], ("nomatch",)), ["zzz"])


class TestModelKeyCanonicalization(unittest.TestCase):
    """§32 - Google's roster names a model `models/<id>`; a pin names the same
    model without the prefix. Both must reach one quota key, or the same
    model gets tracked twice and neither entry's block protects the other."""

    def test_canonical_model_strips_the_prefix(self):
        self.assertEqual(canonical_model("models/gemini-3.1-flash-lite"),
                         "gemini-3.1-flash-lite")

    def test_canonical_model_leaves_an_unprefixed_id_alone(self):
        self.assertEqual(canonical_model("gemini-3.1-flash-lite"),
                         "gemini-3.1-flash-lite")

    def test_a_prefixed_roster_id_is_stripped_before_use(self):
        prov = Provider(key="google", base_url="http://x", secret_name="NOPE",
                        fallback_models=("gemini-3.1-flash-lite",), models_path="/models")
        t = FakeTransport({"models": {"data": [{"id": "models/gemini-3.1-flash-lite"}]},
                          "gemini-3.1-flash-lite": chat_body("ok")})
        client = ProviderClient(prov, opener=t)
        self.assertEqual(client.roster(), ["gemini-3.1-flash-lite"])
        self.assertEqual(chat(client, [{"role": "user", "content": "hi"}]).content, "ok")

    def test_a_prefixed_pin_matches_the_roster_derived_key(self):
        """A caller who pins the roster's own spelling still lands on one key."""
        prov = Provider(key="google", base_url="http://x", secret_name="NOPE",
                        fallback_models=(), models_path=None)
        client = ProviderClient(prov, model="models/gemini-3.1-flash-lite")
        self.assertEqual(client.pinned_model, "gemini-3.1-flash-lite")
        self.assertEqual(client.candidates(), ["gemini-3.1-flash-lite"])


class TestMaxTokensResolution(unittest.TestCase):
    """PM finding, 2026-09-19: lanework.py's flat `max_tokens=4096` truncated
    a thinking model before it ever answered
    (`finish_reason='length'`, nvidia/openai/gpt-oss-20b). `max_tokens` is
    now resolved per request: a model's own entry in
    `Provider.model_max_tokens` if it has one, else `default_max_tokens`,
    else the module-wide `DEFAULT_MAX_TOKENS` - and every one of those is
    overridable by an explicit caller value, highest priority first."""

    def test_resolve_max_tokens_uses_the_models_own_entry_when_present(self):
        prov = Provider(key="p", base_url="http://x", secret_name="NOPE",
                        model_max_tokens={"thinker": 32000}, default_max_tokens=16384)
        self.assertEqual(resolve_max_tokens(prov, "thinker"), 32000)

    def test_resolve_max_tokens_falls_back_to_the_provider_default(self):
        prov = Provider(key="p", base_url="http://x", secret_name="NOPE",
                        model_max_tokens={"thinker": 32000}, default_max_tokens=16384)
        self.assertEqual(resolve_max_tokens(prov, "some-other-model"), 16384)

    def test_resolve_max_tokens_handles_no_model_chosen_yet(self):
        prov = Provider(key="p", base_url="http://x", secret_name="NOPE")
        self.assertEqual(resolve_max_tokens(prov, None), prov.default_max_tokens)

    def test_provider_default_max_tokens_is_16384_unless_overridden(self):
        """The PM's own number, verbatim: "default 16384"."""
        prov = Provider(key="p", base_url="http://x", secret_name="NOPE")
        self.assertEqual(prov.default_max_tokens, 16384)
        self.assertEqual(prov.default_max_tokens, DEFAULT_MAX_TOKENS)

    def test_the_configured_value_reaches_the_request_payload(self):
        """⚠️ THE CORE PROPERTY: not just resolved correctly, but actually
        PUT INTO the request `chat()` sends - the payload the fake
        transport receives is asserted directly, the same way
        `TestTransportDetails` already asserts other payload shape."""
        prov = Provider(key="p", base_url="http://x", secret_name="NOPE",
                        fallback_models=("thinker",), models_path=None,
                        model_max_tokens={"thinker": 32000}, default_max_tokens=16384)
        t = FakeTransport({"thinker": chat_body("ok")})
        chat(ProviderClient(prov, opener=t), [{"role": "user", "content": "hi"}])
        self.assertEqual(t.calls[0]["payload"]["max_tokens"], 32000)

    def test_the_default_applies_when_the_model_has_no_entry(self):
        prov = Provider(key="p", base_url="http://x", secret_name="NOPE",
                        fallback_models=("plain",), models_path=None,
                        default_max_tokens=16384)
        t = FakeTransport({"plain": chat_body("ok")})
        chat(ProviderClient(prov, opener=t), [{"role": "user", "content": "hi"}])
        self.assertEqual(t.calls[0]["payload"]["max_tokens"], 16384)

    def test_an_explicit_chat_call_override_still_wins(self):
        prov = Provider(key="p", base_url="http://x", secret_name="NOPE",
                        fallback_models=("plain",), models_path=None,
                        default_max_tokens=16384)
        t = FakeTransport({"plain": chat_body("ok")})
        chat(ProviderClient(prov, opener=t), [{"role": "user", "content": "hi"}],
                                            max_tokens=999)
        self.assertEqual(t.calls[0]["payload"]["max_tokens"], 999)

    def test_an_explicit_client_constructor_override_still_wins(self):
        """A caller who genuinely wants one fixed budget for the whole
        client's life (not per-model) can still ask for it - the same
        override this class's constructor accepted before this change,
        kept so any existing caller passing max_tokens explicitly is
        unaffected."""
        prov = Provider(key="p", base_url="http://x", secret_name="NOPE",
                        fallback_models=("plain",), models_path=None,
                        model_max_tokens={"plain": 32000}, default_max_tokens=16384)
        t = FakeTransport({"plain": chat_body("ok")})
        chat(ProviderClient(prov, opener=t, max_tokens=777), 
            [{"role": "user", "content": "hi"}])
        self.assertEqual(t.calls[0]["payload"]["max_tokens"], 777)

    def test_the_result_records_the_value_it_actually_used(self):
        """PM ask, 2026-09-19: "record the value used in the ledger" -
        `Turn.max_tokens` is the first link in that chain."""
        prov = Provider(key="p", base_url="http://x", secret_name="NOPE",
                        fallback_models=("thinker",), models_path=None,
                        model_max_tokens={"thinker": 32000})
        t = FakeTransport({"thinker": chat_body("ok")})
        result = chat(ProviderClient(prov, opener=t), [{"role": "user", "content": "hi"}])
        self.assertEqual(result.max_tokens, 32000)

    def test_a_real_provider_entry_has_the_new_default(self):
        """Not a fixture - the ACTUAL nvidia entry that truncated in
        production, confirming the fix reaches it (no per-model override
        registered for it yet, so it gets the provider default)."""
        self.assertEqual(PROVIDERS["nvidia"].default_max_tokens, 16384)
        self.assertEqual(
            resolve_max_tokens(PROVIDERS["nvidia"], "openai/gpt-oss-20b"), 16384)


class TestTimeoutResolution(unittest.TestCase):
    """PM finding, 2026-09-24: `lanework.py`'s flat `timeout=180.0` is the
    identical shape of gap `max_tokens` had - a global constant standing in
    for a per-provider property, measured biting the same way
    (MEASUREMENTS.md §32/§35: `glm-5.3` reproducibly timed out past this
    exact value on two different tasks). `timeout` is now resolved the same
    3-tier way as `max_tokens`: a model's own entry in
    `Provider.model_timeout_s` if it has one, else `default_timeout_s`,
    else `DEFAULT_TIMEOUT_S` (180.0, today's value - unchanged for every
    existing provider) - all overridable by an explicit caller value."""

    def test_resolve_timeout_uses_the_models_own_entry_when_present(self):
        prov = Provider(key="p", base_url="http://x", secret_name="NOPE",
                        model_timeout_s={"slow-local": 600.0}, default_timeout_s=180.0)
        self.assertEqual(resolve_timeout(prov, "slow-local"), 600.0)

    def test_resolve_timeout_falls_back_to_the_provider_default(self):
        prov = Provider(key="p", base_url="http://x", secret_name="NOPE",
                        model_timeout_s={"slow-local": 600.0}, default_timeout_s=180.0)
        self.assertEqual(resolve_timeout(prov, "some-other-model"), 180.0)

    def test_resolve_timeout_handles_no_model_chosen_yet(self):
        prov = Provider(key="p", base_url="http://x", secret_name="NOPE")
        self.assertEqual(resolve_timeout(prov, None), prov.default_timeout_s)

    def test_provider_default_timeout_is_180_unless_overridden(self):
        """Today's flat value, unchanged - existing providers must not move."""
        prov = Provider(key="p", base_url="http://x", secret_name="NOPE")
        self.assertEqual(prov.default_timeout_s, 180.0)
        self.assertEqual(prov.default_timeout_s, DEFAULT_TIMEOUT_S)

    def test_the_configured_value_reaches_the_transport_call(self):
        prov = Provider(key="p", base_url="http://x", secret_name="NOPE",
                        fallback_models=("thinker",), models_path=None,
                        model_timeout_s={"thinker": 600.0}, default_timeout_s=180.0)
        t = FakeTransport({"thinker": chat_body("ok")})
        chat(ProviderClient(prov, opener=t), [{"role": "user", "content": "hi"}])
        self.assertEqual(t.calls[0]["timeout"], 600.0)

    def test_the_default_applies_when_the_model_has_no_entry(self):
        prov = Provider(key="p", base_url="http://x", secret_name="NOPE",
                        fallback_models=("plain",), models_path=None,
                        default_timeout_s=180.0)
        t = FakeTransport({"plain": chat_body("ok")})
        chat(ProviderClient(prov, opener=t), [{"role": "user", "content": "hi"}])
        self.assertEqual(t.calls[0]["timeout"], 180.0)

    def test_an_explicit_chat_call_override_still_wins(self):
        prov = Provider(key="p", base_url="http://x", secret_name="NOPE",
                        fallback_models=("plain",), models_path=None,
                        default_timeout_s=180.0)
        t = FakeTransport({"plain": chat_body("ok")})
        chat(ProviderClient(prov, opener=t), [{"role": "user", "content": "hi"}],
                                            timeout=999.0)
        self.assertEqual(t.calls[0]["timeout"], 999.0)

    def test_an_explicit_client_constructor_override_still_wins(self):
        prov = Provider(key="p", base_url="http://x", secret_name="NOPE",
                        fallback_models=("plain",), models_path=None,
                        model_timeout_s={"plain": 600.0}, default_timeout_s=180.0)
        t = FakeTransport({"plain": chat_body("ok")})
        chat(ProviderClient(prov, opener=t, timeout=77.0), 
            [{"role": "user", "content": "hi"}])
        self.assertEqual(t.calls[0]["timeout"], 77.0)

    def test_a_real_provider_entry_has_the_unchanged_default(self):
        """Not a fixture - the ACTUAL nvidia entry that measured a
        real timeout (§32/§35), confirming the default is still today's
        180s (no per-model override registered for it yet)."""
        self.assertEqual(PROVIDERS["nvidia"].default_timeout_s, 180.0)
        self.assertEqual(
            resolve_timeout(PROVIDERS["nvidia"], "z-ai/glm-5.3"), 180.0)


class TestFailover(unittest.TestCase):
    """§12.1 / §12 - unentitled models 404 and free models 429 transiently."""

    def setUp(self):
        self.prov = Provider(key="p", base_url="http://x", secret_name="NOPE",
                             fallback_models=("bad1", "bad2", "good"), models_path=None)

    def test_404_falls_through_to_the_next_model(self):
        t = FakeTransport({"good": chat_body("ok")})     # bad1/bad2 raise 404
        client = ProviderClient(self.prov, opener=t)
        result = chat(client, [{"role": "user", "content": "hi"}])
        self.assertEqual(result.model, "good")
        self.assertEqual(result.content, "ok")

    def test_429_is_retried_then_falls_through(self):
        t = FakeTransport({"bad1": http_error(429, "slow down"), "good": chat_body("ok")})
        client = ProviderClient(self.prov, opener=t)
        result = chat(client, [{"role": "user", "content": "hi"}], retries_on_429=0)
        self.assertEqual(result.model, "good")

    def test_all_models_failing_reports_each_reason(self):
        """⚠️ 'no model worked' and 'this account is entitled to none of them'
        need different fixes and must not look identical."""
        t = FakeTransport({})
        client = ProviderClient(self.prov, opener=t)
        with self.assertRaises(NoUsableModel) as ctx:
            chat(client, [{"role": "user", "content": "hi"}])
        self.assertEqual(len(ctx.exception.attempts), 3)
        self.assertIn("HTTP 404", str(ctx.exception))

    def test_a_timeout_fails_over_and_is_not_blacklisted(self):
        """🔴 Measured 2026-09-17: a read timeout escaped the client, so one
        slow model crashed the caller instead of failing over.

        BOTH ARMS IN ONE RUN: the 404 model must still be blacklisted, so the
        test cannot pass because nothing is ever marked bad."""
        t = FakeTransport({"bad1": TimeoutError("The read operation timed out"),
                           "good": chat_body("ok")})           # bad2 raises 404
        client = ProviderClient(self.prov, opener=t)
        result = chat(client, [{"role": "user", "content": "hi"}])
        self.assertEqual(result.model, "good")
        self.assertNotIn("bad1", client._known_bad, "a slow minute is not a verdict")
        self.assertIn("bad2", client._known_bad, "control: a 404 still blacklists")

    def test_a_dropped_connection_fails_over_too(self):
        t = FakeTransport({"bad1": ConnectionResetError("reset by peer"),
                           "good": chat_body("ok")})
        result = chat(ProviderClient(self.prov, opener=t), [{"role": "user", "content": "hi"}])
        self.assertEqual(result.model, "good")

    def test_every_model_timing_out_says_so(self):
        """'all timed out' and 'entitled to none' need different responses."""
        t = FakeTransport({m: TimeoutError("slow") for m in ("bad1", "bad2", "good")})
        with self.assertRaises(NoUsableModel) as ctx:
            chat(ProviderClient(self.prov, opener=t), [{"role": "user", "content": "hi"}])
        self.assertEqual([r for _, r in ctx.exception.attempts], ["timed out"] * 3)

    def test_a_pinned_model_is_not_failed_over(self):
        t = FakeTransport({})
        client = ProviderClient(self.prov, opener=t, model="pinned")
        with self.assertRaises(NoUsableModel) as ctx:
            chat(client, [{"role": "user", "content": "hi"}])
        self.assertEqual([m for m, _ in ctx.exception.attempts], ["pinned"])


class TestTransportDetails(unittest.TestCase):
    def test_user_agent_is_sent(self):
        """§12 - Groq's edge answers 403 'error code: 1010' to urllib's default
        User-Agent, which reads exactly like a rejected key."""
        prov = Provider(key="p", base_url="http://x", secret_name="NOPE",
                        fallback_models=("m",), models_path=None)
        t = FakeTransport({"m": chat_body()})
        chat(ProviderClient(prov, opener=t), [{"role": "user", "content": "hi"}])
        self.assertIn("OverMind", t.calls[-1]["headers"]["User-Agent"])

    def test_extra_headers_are_sent(self):
        prov = Provider(key="p", base_url="http://x", secret_name="NOPE",
                        fallback_models=("m",), models_path=None,
                        extra_headers={"X-Title": "OverMind"})
        t = FakeTransport({"m": chat_body()})
        chat(ProviderClient(prov, opener=t), [{"role": "user", "content": "hi"}])
        self.assertEqual(t.calls[-1]["headers"]["X-Title"], "OverMind")

    def test_roster_405_falls_back_to_declared_models(self):
        """§12.2 - Cloudflare's OpenAI-compatible /models answers 405."""
        prov = Provider(key="cf", base_url="http://x", secret_name="NOPE",
                        fallback_models=("@cf/a", "@cf/b"), models_path=None)
        client = ProviderClient(prov, opener=FakeTransport({}))
        self.assertEqual(client.roster(), ["@cf/a", "@cf/b"])

    def test_roster_failure_does_not_prevent_a_call(self):
        prov = Provider(key="p", base_url="http://x", secret_name="NOPE",
                        fallback_models=("m",), models_path="/models")
        t = FakeTransport({"m": chat_body("ok")})       # /models raises 404
        result = chat(ProviderClient(prov, opener=t), [{"role": "user", "content": "hi"}])
        self.assertEqual(result.content, "ok")


class TestAccountScopedBase(unittest.TestCase):
    """§12.2 - Cloudflare's path carries the account id."""

    def test_missing_account_id_is_a_clear_error(self):
        prov = Provider(key="cf", base_url="http://x/{account}/ai/v1",
                        secret_name="NOPE", account_secret_name="DEFINITELY_NOT_SET_12345",
                        fallback_models=("m",), models_path=None)
        client = ProviderClient(prov, opener=FakeTransport({"m": chat_body()}))
        with self.assertRaises(Exception) as ctx:
            chat(client, [{"role": "user", "content": "hi"}])
        self.assertIn("account id", str(ctx.exception).lower())


class TestUsageAccounting(unittest.TestCase):
    """⚠️ The whole project exists to reduce a number nobody had recorded."""

    def setUp(self):
        self.prov = Provider(key="p", base_url="http://x", secret_name="NOPE",
                             fallback_models=("m",), models_path=None)

    def body_with_usage(self, prompt=100, completion=20):
        b = chat_body("hi")
        b["usage"] = {"prompt_tokens": prompt, "completion_tokens": completion,
                      "total_tokens": prompt + completion}
        return b

    def test_usage_is_read_from_the_response(self):
        t = FakeTransport({"m": self.body_with_usage()})
        result = chat(ProviderClient(self.prov, opener=t), [{"role": "user", "content": "hi"}])
        self.assertTrue(result.usage.reported)
        self.assertEqual(result.usage.total_tokens, 120)
        self.assertEqual(result.usage.prompt_tokens, 100)

    def test_a_provider_reporting_nothing_is_UNKNOWN_not_zero(self):
        """⚠️ Zero is a number; 'it did not say' is not. Recording silence as
        zero would make a quiet provider look free."""
        t = FakeTransport({"m": chat_body("hi")})
        result = chat(ProviderClient(self.prov, opener=t), [{"role": "user", "content": "hi"}])
        self.assertFalse(result.usage.reported)
        self.assertIn("INCOMPLETE", str(result.usage))

    def test_totals_are_derived_when_only_the_parts_are_given(self):
        b = chat_body("hi")
        b["usage"] = {"prompt_tokens": 7, "completion_tokens": 3}
        t = FakeTransport({"m": b})
        result = chat(ProviderClient(self.prov, opener=t), [{"role": "user", "content": "hi"}])
        self.assertEqual(result.usage.total_tokens, 10)

    def test_a_sum_containing_an_unreported_call_is_marked_incomplete(self):
        """⚠️ One silent call makes the total a FLOOR, not a figure - and a
        floor presented as a figure is how a cost estimate becomes flattering."""
        reported = Usage(10, 5, 15, reported=True)
        silent = Usage(reported=False)
        total = reported + silent
        self.assertEqual(total.total_tokens, 15)
        self.assertFalse(total.reported)
        self.assertIn("INCOMPLETE", str(total))


class TestUsageIdentityElement(unittest.TestCase):
    """⚠️ An all-zero Usage has TWO possible meanings and the default was the
    wrong one for summing: `Usage()` means "a call happened and reported
    nothing", while an accumulator's starting value means "nothing summed yet".
    Using the former as the latter marked every total INCOMPLETE, including
    totals where every call had reported."""

    def test_zero_is_reported_and_the_default_is_not(self):
        self.assertTrue(Usage.zero().reported)
        self.assertFalse(Usage().reported)

    def test_summing_from_zero_preserves_reported(self):
        total = Usage.zero() + Usage(10, 5, 15, reported=True)
        self.assertTrue(total.reported)
        self.assertEqual(total.total_tokens, 15)

    def test_summing_from_the_default_would_not_have(self):
        """The control that shows the distinction is load-bearing."""
        self.assertFalse((Usage() + Usage(10, 5, 15, reported=True)).reported)


class TestTruncationIsDistinguishable(unittest.TestCase):
    """🔴 MEASURED THREE TIMES, on three models, each time read as incapacity.

    gemini-3.6-flash returned 2-8 visible characters at max_tokens=160 and every
    rule scored VOID. qwen3:8b at max_tokens=600 executed nothing and scored
    SILENT; at 2000 - same schemas, same task - it completed. A budget problem
    and a refusal are indistinguishable in the CONTENT. Only finish_reason
    separates them.
    """

    def setUp(self):
        self.prov = Provider(key="p", base_url="http://x", secret_name="NOPE",
                             fallback_models=("m",), models_path=None)

    def result_with(self, reason):
        b = chat_body("")
        b["choices"][0]["finish_reason"] = reason
        t = FakeTransport({"m": b})
        return chat(ProviderClient(self.prov, opener=t), [{"role": "user", "content": "hi"}])

    def test_length_is_truncation(self):
        self.assertTrue(self.result_with("length").truncated)

    def test_provider_specific_spellings_are_caught(self):
        for reason in ("max_tokens", "MAX_OUTPUT_TOKENS", "Length"):
            with self.subTest(reason=reason):
                self.assertTrue(self.result_with(reason).truncated)

    def test_a_normal_stop_is_not_truncation(self):
        """The control - a finished reply must not be blamed on the budget."""
        self.assertFalse(self.result_with("stop").truncated)

    def test_a_tool_call_finish_is_not_truncation(self):
        self.assertFalse(self.result_with("tool_calls").truncated)

    def test_a_missing_finish_reason_is_not_truncation(self):
        """⚠️ Absent means unknown, and unknown must not become an accusation
        against our own configuration any more than against the model."""
        self.assertFalse(self.result_with(None).truncated)


class LocalRigProvider(unittest.TestCase):
    """The multi-GPU box CireSnave is building is one more local OpenAI-compatible
    server (LOCAL-MODEL-DISPATCH-DESIGN.md section 1-2). Its address is not known
    yet, so it is OFF until OVERMIND_RIG_BASE_URL is set: a provider that is
    always 'available' would be tried first and fail with a transport error on
    every dispatch while the box does not exist."""

    def avail(self, **env):
        from unittest import mock
        from overmind.providers import available_providers
        keep = {k: v for k, v in os.environ.items() if k != "OVERMIND_RIG_BASE_URL"}
        keep.update(env)
        with mock.patch.dict(os.environ, keep, clear=True):
            return available_providers()

    def test_only_the_two_local_servers_are_marked_local(self):
        self.assertEqual({k for k, p in PROVIDERS.items() if p.local}, {"ollama", "rig"})

    def test_rig_is_not_available_without_an_address(self):
        self.assertNotIn("rig", self.avail())

    def test_rig_is_available_once_an_address_is_set(self):
        self.assertIn("rig", self.avail(OVERMIND_RIG_BASE_URL="http://10.0.0.5:8000/v1"))

    def test_an_empty_address_counts_as_unset(self):
        self.assertNotIn("rig", self.avail(OVERMIND_RIG_BASE_URL=""))

    def test_ollama_stays_available_with_no_address_at_all(self):
        """Control: the existing local provider must not have been switched off."""
        self.assertIn("ollama", self.avail())

    def test_the_address_comes_from_the_environment_without_a_trailing_slash(self):
        from unittest import mock
        with mock.patch.dict(os.environ, {"OVERMIND_RIG_BASE_URL": "http://10.0.0.5:8000/v1/"}):
            self.assertEqual(PROVIDERS["rig"].resolved_base(), "http://10.0.0.5:8000/v1")

    def test_an_unset_address_is_a_named_error_not_a_guessed_url(self):
        from unittest import mock
        from overmind.providers import ProviderError
        env = {k: v for k, v in os.environ.items() if k != "OVERMIND_RIG_BASE_URL"}
        with mock.patch.dict(os.environ, env, clear=True):
            with self.assertRaises(ProviderError) as cm:
                PROVIDERS["rig"].resolved_base()
        self.assertIn("OVERMIND_RIG_BASE_URL", str(cm.exception))

    def test_rig_needs_no_token(self):
        from unittest import mock
        env = {k: v for k, v in os.environ.items() if k != "OVERMIND_RIG_API_KEY"}
        with mock.patch.dict(os.environ, env, clear=True):
            self.assertEqual(ProviderClient("rig")._headers()["Authorization"], "Bearer unused")

    # --- audit 2026-10-18 (group5 finding 2): the bearer token and the address ---

    def test_an_address_that_is_not_http_is_refused(self):
        from unittest import mock
        from overmind.providers import ProviderError
        for bad in ("file:///etc/passwd", "ftp://10.0.0.5/v1", "10.0.0.5:8000/v1",
                    "http://", "http://user:pw@10.0.0.5/v1"):
            with mock.patch.dict(os.environ, {"OVERMIND_RIG_BASE_URL": bad}):
                with self.assertRaises(ProviderError, msg=bad):
                    PROVIDERS["rig"].resolved_base()

    def test_a_real_key_is_not_sent_over_cleartext_to_a_remote_host(self):
        from unittest import mock
        env = {"OVERMIND_RIG_API_KEY": "real-key-123456",
               "OVERMIND_RIG_BASE_URL": "http://203.0.113.9:8000/v1"}
        with mock.patch.dict(os.environ, env):
            self.assertEqual(ProviderClient("rig")._headers()["Authorization"],
                             "Bearer unused")

    def test_a_real_key_is_sent_over_https_or_to_loopback(self):
        """Control: the guard must not strip the key from every local provider."""
        from unittest import mock
        for url in ("https://rig.example/v1", "http://127.0.0.1:8000/v1"):
            env = {"OVERMIND_RIG_API_KEY": "real-key-123456", "OVERMIND_RIG_BASE_URL": url}
            with mock.patch.dict(os.environ, env):
                self.assertEqual(ProviderClient("rig")._headers()["Authorization"],
                                 "Bearer real-key-123456", url)

    def test_only_a_local_provider_may_take_its_address_from_the_environment(self):
        from overmind.providers import Provider
        with self.assertRaises(ValueError):
            Provider(key="x", base_url="https://api.example/v1", secret_name="X_KEY",
                     base_url_env="X_BASE_URL")

    def test_every_shipped_provider_passes_the_new_checks(self):
        """Control: constructing the table at import already ran them."""
        self.assertIn("groq", PROVIDERS)

    def test_a_hosted_provider_is_still_not_local(self):
        """Control: `local` must not have leaked onto a provider that needs a key."""
        self.assertFalse(PROVIDERS["groq"].local)


if __name__ == "__main__":
    unittest.main(verbosity=2)
