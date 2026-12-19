# Changelog

## 0.16.2 (probe npm lockfile refresh, OverMind#207, 2026-12-19; allocated by pm-assist)

- probe/package-lock.json: dependabot probe-npm group, 3 updates.

## 0.16.1 (CI only: SUP-016 migration, `.github/spdx_gate.py` retired, coderipper 0.52.7; spec lines corrected; 2026-12-19; allocated by pm-assist)

- Deleted `.github/spdx_gate.py` and its `ci.yml` steps; the `spdx` job now runs only `coderipper check SUP-016 --deny medium`. `.coderipper.toml` `copyright_expected` loses `spdx_gate.py`. `ARCHITECTURE-LAYERS-SPEC.md` no longer says the gate stays (§4 table, §5).
- No Cargo lockfile here, so the serde/serde_json lock refresh has nothing to refresh in this repo (`probe/package-lock.json` is npm).

## 0.16.0 (**Breaking**; A4 remainder: `Handler.turn`, neutral tool schemas, OverMind#206, 2026-12-15; allocated by pm-assist)

- **Breaking:** the loop talks to a handler. `run_agent`, `curate_now`, `DispatchService`, `service_from_config` and `run_task` take an `openai_chat.OpenAIChatHandler(client)` (any object with `turn(messages, tool_schemas, limits) -> Turn`), not a model client.
- **Breaking:** `ProviderClient.chat` / `RoutedClient.chat` are replaced by `post(payload, accept=...) -> providers.Response`. `providers.ChatResult` is now `openai_chat.Turn`.
- **Breaking:** tool schemas are wire-neutral, `{name, description, parameters}`: `run_agent`'s `tools`, `lanework.schemas()`, `fork.fork_schema()`, `mcp_tools.convert_tool`/`convert_tools`, `McpToolSource.schemas()`. Only the handler builds the OpenAI function shape. `run_agent` raises `ValueError` for a schema with no name.
- **Breaking:** `openai_chat.request_payload` no longer takes `model` or `max_tokens` (the model client adds them), and `tools=` is now `tool_schemas=`.
- New: `openai_chat.Handler`, `OpenAIChatHandler`, `Turn`, `Limits`, `function_schema`; `lanework.build_handler`.
- Import direction: `providers -> openai_chat` is gone; `openai_chat -> providers` and `lanework -> openai_chat` are new.
- NOT done: messages between the loop and the handler are still OpenAI-shaped dicts.

## 0.15.1 (probe lockfile: jose 6.2.18 -> 6.3.0, OverMind#204, 2026-12-09; allocated by pm-assist)

- `/probe` lockfile only (dependabot); not breaking.

## 0.15.0 (**Breaking**; A4, with A2: the OpenAI wire format moves to `openai_chat`, OverMind#205, 2026-12-09; allocated by pm-assist)

- **Breaking:** `detect_smuggled_tool_call` (was `overmind.gate`) and `normalise_for_echo` (was `overmind.providers`) now live in the new `overmind.openai_chat`, with `tool_result_message`, `call_signature`, `parse_arguments`, `request_payload` and `first_choice`.
- **Breaking:** the module `overmind.ledger` is now `overmind.results_ledger`, so it is no longer confused with `gate.Ledger`. File paths and record format are unchanged.
- `dispatch_mcp` clones through `lanework.run_argv` (was a near-copy of lanework's runner); `git` is now resolved with `shutil.which`.
- `tests/test_import_direction.py`: the new edges. One, `providers -> openai_chat`, runs opposite to the layer table and is marked so.
- NOT done: no `Handler.turn` interface; the loop still reads `ChatResult`; `mcp_tools.convert_tool` still builds tool schemas.

## 0.14.50 (A3 P3.6: the orchestrator reads back what loaded; probe-npm group, OverMind#203, 2026-12-09; allocated by pm-assist)

- `task_executor.build_task_executor` compares the `LoadedManifest` with the `SessionConfig` it wrote (plug-ins, versions, order, tool names, services) before the pipeline starts; any difference raises, which `run_task` reports as an ERROR verdict. Tests: `tests/test_task_manifest.py`.
- `/probe` lockfile: the dependabot `probe-npm` group of 9 updates (#202).
- NOT done: no source-hash pins; `run_task` still runs the pipeline in its own process (it does not use `harness.session.spawn`).

## 0.14.49 (CI only: coderipper portfolio pin 467fd259 and the SUP-016 licence gate beside spdx_gate.py, OverMind#201, 2026-11-26; allocated by pm-assist)

- CI only; no code change; not breaking.

## 0.14.48 (docs: ROADMAP 6/6b DONE, Phase 0 Step 3 ticked, OverMind#199, 2026-11-25; allocated by pm-assist)\n\n- Docs only: ROADMAP and the phase0 import-direction plan updated. No code change.

## 0.14.47 (docs and CI pin: ROADMAP, coderipper portfolio pin dc45e36, OverMind#198, 2026-11-24; allocated by pm-assist)\n\n- Docs and CI only: ROADMAP updated; the CodeRipper portfolio pin moves to dc45e36. No code change.

## 0.14.46 (docs: ROADMAP R1-R5 done, README, USER-REPO-APP-FOLDERS-SPEC.md removed, OverMind#197, 2026-11-21; allocated by pm-assist)

- Docs only: README and ROADMAP updated; `USER-REPO-APP-FOLDERS-SPEC.md` deleted. No code change.

## 0.14.45 (probe: probe-npm dependabot group, 7 updates, 2026-11-19)

- `/probe` npm dependencies: the dependabot `probe-npm` group of 7 updates (`probe/package.json`, `probe/package-lock.json`; dependabot PR #196). Non-breaking.

## 0.14.44 (probe: hono 4.13.13 -> 4.13.19, dependabot grouping, 2026-11-18; provisional number)

- `/probe` lockfile: `hono` 4.13.13 -> 4.13.19 (folds in dependabot #193, which could not go through the gate: no stamper route for a lockfile-only bot PR). `hono` is transitive (via `@modelcontextprotocol/sdk` 1.32.0, with `@hono/node-server` 2.1.8); `probe/package.json` is unchanged. Release notes 4.13.14-4.13.19 read: no breaking changes; security fixes in 4.13.16 and 4.13.18 (validator, bodyLimit, mount, serveStatic, RegExpRouter, css, csrf). Command: `npm update hono --package-lock-only` in `/probe`, same 3-line lockfile diff as #193; `npm ci` clean, `npm audit` 0 vulnerabilities, a Hono request plus the SDK and `@hono/node-server` imports run.
- New `.github/dependabot.yml` (none existed): `/probe` npm, weekly, one grouped PR, `dependency-type: all` so transitive packages are covered.
- NOT done: the probe's own Python/TS scripts were not re-run (none import hono directly); no dependabot fragment route (pm-platform's question).

## 0.14.43 (lanework: redact directories with a space, OverMind#192, 2026-11-17; provisional number)

- `lanework._ABS_DIRS` now matches a directory component that contains a space, so `check_label` reduces `C:\Program Files\Python315\python.exe` to `python.exe`. Before, the interpreter path was published whole in the PR body and commit message whenever the interpreter lived under a spaced directory; `test_public_text_carries_no_local_paths` was red on main for that reason (code wrong, test right).
- Tests: `test_a_directory_with_a_space_is_removed_too` (red on the old regex, green on the new; includes a control that a relative argument with spaces stays whole). `test_lanework.py`: 42 pass.
- NOT done: other public text (e.g. a model-supplied string) is not scanned for paths, only the check label; a path with a space but no separator after it (a bare `C:\Program Files`) is still not matched.

## 0.14.42 (sandbox seam: antspawn#49 exit codes, 2026-11-16; provisional number)

- `sandbox_check.run_check` reads `<results>/spawn-result.json` first (`status` exited|timed_out|killed|refused|error is authoritative); refusal is 125 and a spawn-side error 126 (was both 2). Without the file, 125/126 are still "NOT run" (a job exiting 125/126 looks identical by code: said so in the tail). A job exiting 2 is now an ordinary job failure (negative control `test_a_job_that_itself_exits_2_is_a_job_failure_not_a_refusal`).
- The job's `stdout.tail` / `stderr.tail` are returned in the tail (windows-sandbox: combined `stdout.tail`; the old `windows-sandbox.cmd.log` is a fallback). With process code 0, any status but `exited` with `exit_code` int 0 (or absent) is never a pass (timed_out, killed, unknown, malformed `exit_code`); nested-JSON `RecursionError` falls back to the code. Found by the Sonnet review.
- Tests: 12 new + 1 reworked in `tests/test_sandbox_check.py`; seven mutations each red on named tests. Full suite: 1 failure, `test_lanework...test_public_text_carries_no_local_paths`, which also fails on origin/main 2920f08 (this box's interpreter path under `Program Files`), not caused here.
- NOT done: every sandbox claim stays UNMEASURED (no live Windows Sandbox run, board 321); `account` tails need antspawn's `spawn-runner` redeployed (antspawn says UNVERIFIED); the real `spawn` binary was not run against this code.
- also: `@hono/node-server` 2.1.5 -> 2.1.8 in `/probe` via #190 (dependabot, lockfile only; merged 2026-11-16 by the gate, covered by this version).

## 0.14.41 (A3 R4: a Synapse source for `DispatchService`, 2026-10-31; provisional number)

PM [TASK] 2026-10-31 (ROADMAP R4, ruled 2026-10-30): `src/overmind/synapse_source.py`, Synapse as it is today, no new cross-project contract.
- **`SynapseSource(role)`** reads `synapse inbox` (one JSON line per message), acks with `synapse ack`, replies with `synapse send` (`.send(to_entity, text)` is the reply tool; the target must be a plain `role@account`, the text goes on stdin). It sets the notification's top-level `authenticated_sender` from the line's `from` (the sender's global id as the daemon verified it) and from NOTHING else; a `from` that is not `role@account` authenticates nobody.
- **Negative control** (`test_a_claim_in_the_body_summary_cwd_entity_or_extra_field_is_ignored`, `test_control_a_spoofed_request_is_refused_by_the_service_and_the_real_one_runs`): a body, `from_summary`, `from_cwd`, `from_entity`, `sender_vouched` or an extra line field claiming `authenticated_sender` changes nothing.
- **`service_from_config(config, source, executor, client, **kw)`** builds the service with `allowed_senders=SessionConfig.dispatch_senders`.
- Delivery is at-most-once for the job: a message is acked BEFORE it is handed over and one whose ack FAILED is not handed over (Synapse re-sends it; after its cap it is dead-lettered). A redelivery of an acked message is recognised by id. A crash between the ack and the job drops the request. `.send` RAISES on a bad target or a failed `synapse send`, so the gate records an error rather than a reply; the inbox is split on newline only (the CLI prints U+2028 raw); stdin is bytes (no CR LF on Windows).
- Tests: `tests/test_synapse_source.py` (26). Thirteen mutations, each red on named tests (a claimed field read; identity shape unchecked; ack result ignored; redelivery handed over; allowlist unwired; send target unchecked; non-text body shown; `splitlines`; spin on an empty poll; a real identity truncated; a failed send returned as a string; text-mode stdin; no `--` before the ack id). A Sonnet review found no authentication blocker; its seven findings are fixed.
- NOT done: nothing starts `DispatchService.serve` in a process yet (no entry point; `lanework`/P3.6 or a later row owns it), and the gate that wraps `SynapseSource.send` must declare it reversible for the reply to go out; not run against a live daemon (UNMEASURED: the `inbox` line shape is read from synapse `origin/main` `inbox_line`, not captured); a `from` is only as good as the daemon's verification; no per-sender rate limit; the CLI's 30 s timeout is a guess.

## 0.14.40 (CI: repin the CodeRipper portfolio workflow to 0.10.0, 2026-10-31; provisional number)

PM [TASK]: `.github/workflows/ci.yml` pins `ciresnave/coderipper/.github/workflows/portfolio.yml` at `b45eb41` (CodeRipper 0.10.0, default-branch exclusion; the pin agentlife, releaseant and antspawn use) instead of `c665210`. One line; no code change, no waiver added.

## 0.14.39 (A3: the ninth, observe-only hook `on_model_step`, 2026-10-31; provisional number)

PM ruling 2026-10-31 ([FIX] on the activity-report ASK): both activity-reporting routes need a per-model-step event, so wire one. DEVIATION FROM THE WORDING, flagged to the PM: the ruling said "`on_model_output` fires per model step", but `on_model_output` is a CONTROL hook that fails closed (a raising plug-in becomes `Stop`), which contradicts its own condition "a plug-in error must not break the step". It stays unwired and unchanged; the event is a new observe-only hook beside `on_tool_outcome`.
- **`Plugin.on_model_step(ctx, ModelStep)`** (additive; `API_VERSION` stays 1): `ModelStep(step, model, provider, tool_calls, truncated)` and nothing else (no text, no arguments). `Pipeline.observe_model_step` calls every plug-in, each with its own copy, with the allowance cleared; an exception goes to `observer_errors` ("... on_model_step raised ...") and changes nothing.
- **`run_agent`** calls `executor.observe_model_step(...)` if the executor has one (`PipelineExecutor` does; a plain `GatedExecutor` does not, so its runs are byte-for-byte unchanged), after every model call that RETURNED and before any tool call in it runs.
- Tests: `tests/test_harness_model_step.py` (6). Mutations, each red on named tests: `run_agent` never reporting; a raising plug-in escaping; a content field added to `ModelStep`; every plug-in handed the SAME step object (one tampering with it through `object.__setattr__` changed what the next saw: each now gets its own copy).
- Known, same as `on_tool_outcome`: only `Exception` is caught (a `SystemExit` raised by a hook ends the run); a slow hook stalls the step (nothing times it out).
- NOT done: `fork` children are not reported (their loop is `fork.run_child`); the reporter itself (nothing here makes a network call: the Synapse call shape is the Synapse lane's design note); a per-step report from a run that crashes inside the model call.

## 0.14.38 (A3 follow-up R1: two slice-3 paths run, not read, 2026-10-31; provisional number)

OverMind roadmap row R1 (PM ruling 2026-10-30, OverMind#177). Tests only; no source change.
- `test_the_child_closes_the_service_when_stdin_reaches_eof` (real child via `spawn`): the parent's pipe is closed with no `stop` command; the child exits 0 and its service's `close` ran once (marker file), while it was still open before (control).
- `TestForkChildServices` (fork child pipeline built from the `declared=` snapshots): a tool whose plug-in declared `srv` reaches it in the child; a tool in another plug-in that declared nothing is refused ("not declared").
- Mutations, each red on a named test only: the EOF path ending in `os._exit(0)` (skipping the `finally` close); the child's declarations stripped of services; every tool given every service.
- NOT done: the fork child's service CLOSE (the parent owns the services; the child never opens any); the EOF path with a service that is mid-call.

## 0.14.37 (A3 follow-up R2: an interrupt while a service is being opened, 2026-10-31; provisional number)

OverMind roadmap row R2 (PM ruling 2026-10-30). `open_services` caught only `Exception` around the register step, so a `BaseException` (KeyboardInterrupt) after an opener returned left that service open and, if `register_service` had already run, in the registry. Now an interrupt raised inside the register step closes the service and unregisters it, but only the entry that is its own (a pre-existing entry of the same name is left alone); the services opened earlier were already closed on any `BaseException`. Tests: two in `TestOpenServices` (mutations: the old code, and dropping the own-entry guard, each turn a named test red).
- NOT done / cannot be done here: the few bytecodes between `opener(ref)` returning and entry to the `try` (not closable in pure Python); an opener that itself raises `BaseException` (or `Exception`) after acquiring part of what it opens: the harness never gets that object, so there is nothing to close. The `open_services` docstring now says an opener must release its own partial state before it raises.

## 0.14.36 (A3 follow-up R3: a valueless `--openers` / `--registry`, 2026-10-30; provisional number)

OverMind roadmap row R3 (PM ruling 2026-10-30). `--openers` or `--registry` as the last argv token raised `IndexError` in `session_main._main` before the handshake. Now `_flag_value` raises `ValueError`, `_main` prints `session_main: <flag> needs a value` to stderr and returns 1 (no handshake, nothing opened). Tests: `TestArgv` in `tests/test_harness_session.py` (mutation: the old parsing turns both flags' cases red). NOT done: a flag followed by another flag still takes it as the value (fails later as `refused`), and the first of a repeated flag wins.

## 0.14.35 (A3: dispatch.py wired to lanework for authenticated, allowlisted senders, 2026-10-30; provisional number)

PM ruling 2026-10-30: option A. **INERT BY DESIGN until a transport adapter that authenticates exists** (ROADMAP R4): OverMind has no Synapse source adapter and FAM never sets `authenticated_sender`, so today every structured request is refused "no authenticated sender" and nothing runs.
- `Dispatch.authenticated_sender`: read ONLY from the notification's top-level `authenticated_sender` (a transport adapter's field), validated `role@account`; never from `meta`, `from_entity` or the text.
- A structured request (`{"overmind_request": 1, "repo", "prompt", "check_profile"? | "check"? | "docs_only"?, "writable"?, ...}`, parsed by `dispatch.parse_request`; `requirements_url` and unknown keys refused) is acted on by `DispatchService` only for an authenticated sender on `allowed_senders` (empty by default); authentication and authorisation come BEFORE parsing, so an unauthorised sender learns nothing about the format. It runs `dispatch_mcp.dispatch(request, publish=False)` ALWAYS; the result goes back to the authenticated sender ONLY. A request with no authenticated sender is audited and gets NO reply (`from_entity` is the sender's own claim: replying to it would let any peer make this service message an arbitrary entity; the PM's ruling said a refusal reply, this is a deliberate narrowing, one line to flip). Anything without the marker takes today's `run_agent` path unchanged (pinned by tests).
- `SessionConfig.dispatch_senders` (optional; absent means nobody; `role@account` validated, unique, no wildcards; round-trip tested; `to_dict` omits it when empty).
- `DispatchRequest.check` (a message only; the MCP tool cannot set it): an agent-supplied argv becomes a `Task` with `check_sandbox=True`, never `trusted_author`, public label `AGENT_CHECK_NAME`; exclusive with `check_profile` and `docs_only`. The `check-policy` plug-in then runs it in the sandbox (P3.7, UNMEASURED) or refuses.
- Every refusal and run is audited (`ledger.append_audit`, `~/.overmind/dispatch_audit.jsonl` or `OVERMIND_DISPATCH_AUDIT_FILE`): authenticated sender (or null), the claimed sender, the sha256 of the request text, kind.
- An audit line that cannot be written means the request does NOT run (`ledger.append_audit` now returns whether it wrote). Deeply nested JSON containing the marker is free-form, not a `RecursionError` that kills `serve`.
- Tests: `tests/test_dispatch_wiring.py` (33). Mutations, each red on named tests: publish True; identity read from meta/from_entity; unauthenticated accepted; allowlist unchecked; request hash not logged; marker not required; `requirements_url` accepted; `check` exclusivity dropped; result sent to the claimed name (twice: the first version replied to it for unauthenticated senders, which the reviewer caught); audit failure ignored; recursion crash; duplicate sender accepted; any string an identity; agent check not offered the sandbox; agent check trusted.
- NOT done: the Synapse source adapter (R4); nothing constructs `DispatchService` with `SessionConfig.dispatch_senders` yet; antspawn#49's new `spawn run` exit codes (adapt when it lands); `DispatchService` still speaks FAM's reply tool (`fam_send_message`, `to_entity`).

## 0.14.34 (A3 P3.7: the sandbox seam, 2026-10-30; provisional number)

PM ruling 2026-10-30: option A (the `spawn` CLI as a subprocess, `OVERMIND_SPAWN`, no launcher named, refuse when `spawn` finds none certified), python-only in v1, and EVERY SANDBOX CLAIM UNMEASURED: no VM was started (live Windows Sandbox runs are held on board 321, CireSnave's call). The result contract is the antspawn lane's, from `src/main.rs` at origin/main ecb6f76 (quoted in `sandbox_check.py`).
- **New `sandbox_check.py`**: `refusal_for` (python only; `cargo`/`go`/`npm`/`pnpm`/`yarn`/`pip`/`uv` refused as needing the network the rule forces off, anything else as not python), `job_spec` (checkout and the python install mapped read-only, one scratch mount, `network = "off"`, a time limit, the isolation capabilities left at AntSpawn's default so `spawn` itself refuses a launcher that lacks them, no `[[output]]`), `SandboxRunner` (`from_env` reads `OVERMIND_SPAWN` and `OVERMIND_SANDBOX_PYTHON`; `available` runs `spawn providers` and needs a line `satisfies all needs`, starting no VM; `run_check` runs `spawn run <spec> --results <dir>`, 0 is the only pass, spawn's own exit 2 with a `spawn:` message is "not run", 124 is a timeout, and a `windows-sandbox.cmd.log` in the results is appended when that launcher collected it).
- **`check-policy` takes the sandbox**: a check that is not the registry's, not docs-only and not a trusted author's is, when the orchestrator OFFERS the sandbox (`Task.check_sandbox`, default False; a task file may set it, since it only offers a sandbox and lowers privilege), accepted only if it is a python check and `available()` passes; the plug-in then exposes `check_runner` and `Workspace.check` (the model's `run_check` tool AND the harness's own reading) calls it instead of running the argv here. Otherwise the session is refused, never run on the host. `LaneResult.check_isolation` says `sandboxed by spawn (UNMEASURED: no VM was started)`.
- Registry: `check-policy` takes `sandbox: bool`; `workspace-tools` takes `check_runner_from: "check-policy"` and reads the decision at CALL time (the policy decides at `on_session_start`, after the tools plug-in is built: the first version read it at build and ran the model's `run_check` on the host, which the end-to-end test caught).
- Tests: `tests/test_sandbox_check.py` (36, against a fake `spawn` script on disk; the known-bad control is the same check run by a trusted author, which writes a marker file outside the worktree). Mutations, each red on named tests: check routed to the host; availability unchecked; sandbox used with none offered; network on; checkout writable; spawn's error read as a pass; `--launcher naive`; every argv accepted; a launcher that lacks something accepted; `Workspace.check` ignoring the runner; the executor not offering the sandbox; the model's tool left on the host.
- NOT done / UNMEASURED: the isolation of a real run (no VM started; guest paths `C:\work`, `C:\python`, `C:\scratch` and the python mapping are the shape the spec allows); the cost of a python check in a VM; a check's output is captured only from `windows-sandbox`'s `cmd.log` (the antspawn lane's row 22 will return `stdout.tail`/`stderr.tail`/`spawn-result.json` for all launchers); `cargo`, `go`, `npm`, `pnpm`, `make` and every non-python check are REFUSED; Windows Sandbox runs one VM at a time (measured by the antspawn lane); `dispatch.py` is still unconnected (the next row sets `check_sandbox`).

## 0.14.33 (A3 P3.5 follow-up: the run record says where the check ran, 2026-10-30; provisional number)

The PM's two conditions on #180 landed after the gate pinned its head, so they are here.
- **Run record (PM ruling 2026-10-30):** `LaneResult.check_isolation` and the PR body say where the check ran: `external, unsandboxed` (registry entry), `trusted author's check, unsandboxed`, or `docs-only: no check ran`. Every value says unsandboxed until P3.7. A check with no declared effect is denied (fail closed; `test_an_entry_with_no_declared_effects_is_refused`).
- Tests: `TestIsolationIsRecorded` (3) and an assertion in `test_a_pass_is_committed_pushed_and_opened`; mutations: `unsandboxed` dropped from the wording, the result not carrying it, the PR body not carrying it, each red on a named test. Fail-closed on an undeclared effect is already on main (`test_an_entry_with_no_declared_effects_is_refused`).

## 0.14.32 (A3 P3.5: the `check-policy` plug-in, 2026-10-30; provisional number)

DESIGN-PROPOSAL 7.5 (CireSnave 2026-10-28), plan P3.5. Provenance design is the plan's proposal, unchanged.
- **New plug-in `check-policy`** (`check_policy_plugin.py`, registered in `default_registry`; first in the `run_task` pipeline). At `on_session_start` it refuses the session unless the task's `check` EQUALS `repo_probe.infer_check(worktree, check_profile).check` AND that registry entry declares its effects, or equals `DOCS_ONLY_CHECK`, or `trusted_author` is set. Refusal is an ERROR verdict before any process starts. A caller-supplied argv, a registry argv for another repo or profile, an unknown profile and a refused inference are all refused.
- **`Task.check_profile`** (set by `dispatch_mcp.build_task` from the request) and **`Task.trusted_author`** (default False; `lanework.main` sets it for a hand-run `task.json`; `Task.from_json` refuses the key, so no file or message can claim it).
- **Effects declared**: `repo_probe.CHECK_TABLE_EFFECTS` / `NAMED_CHECK_PROFILE_EFFECTS` (`sandbox-safe | external`) plus `check_effect`; tests require every table and profile entry to be declared. ASSESSMENT for the PM: all eleven are `external` (they run the checkout's code, including what the model just wrote, and fetch dependencies); none is measured in a sandbox. Whether to ALSO sandbox them is the PM's call and P3.7's work.
- Tests: `tests/test_check_policy.py` (23). `test_lanework.RepoCase.task` now builds a trusted task (a hand-written one). Mutations, each red on named tests: trusted ignored; argv equality dropped; effects not required; docs-only dropped; policy never refuses; file may claim `trusted_author`; CLI does not trust; dispatch drops the profile; executor drops the profile (first version survived; test added); executor trusts everyone; a profile left undeclared.
- NOT done: no sandbox (P3.7); `dispatch.py` still unconnected for agent-generated argvs; `check-policy` runs once at session start, so a worktree that changes before the check is not re-read; `Task.check` stays a plain list.

## 0.14.31 (A3 P3.4: `lanework.run_task` on the pipeline, 2026-10-30; provisional number)

- Changed: `run_task` hands the agent a `PipelineExecutor` over the plug-in pipeline `default_registry.REGISTRY` builds (`ledger`, `gate` with `workspace-confined` then `deny-unless-declared` over the six workspace tools, `workspace-tools`), via the new `task_executor.build_task_executor`. Same policies, same task fields (`writable`, `protected_globs`, the tracked-file list). The harness's own readings after the run (`changed_files`, the check) still use `run_task`'s plain `Workspace`. New: `Pipeline.plugins` (read-only tuple). `lanework` imports `task_executor` lazily inside `run_task` (a call-time cycle, like `agent` -> `fork`); the import-direction allow-list names the three edges.
- `dispatch`: nothing to move. `DispatchService` takes any executor and builds none; a test now runs it over a `PipelineExecutor`. (`mcp_tools`' docstring example still shows `GatedExecutor`; unchanged.)
- Evidence: `test_lanework.py`'s 41 tests (real git repos, scripted model, written against `GatedExecutor`) pass unchanged on the pipeline; `tests/test_task_executor.py` (5) adds what they cannot see. Mutations, each red on a named test: tracked list dropped (`test_write_file_creates_but_never_replaces_a_tracked_file`); protected globs dropped (`test_protected_globs_are_refused_even_when_they_match_writable`); gate `writable` widened (survived `test_lanework`, because the workspace tools repeat the check; red on `test_the_gate_policy_refuses_a_write_outside_writable`); `deny-unless-declared` dropped (`test_a_fix_that_passes_is_PASS`); only `list_files` declared reversible (many); `run_task` back on `GatedExecutor` (`test_run_task_gives_the_agent_a_pipeline_executor`).
- Review (Sonnet) found no behaviour change on a reachable path (old and new executors compared side by side on identical calls, incl. a CRLF file). Fixed from it: a ledger/observer failure, which the pipeline swallows into `observer_errors`, is now an ERROR verdict (the old path let it escape), red on `test_a_ledger_failure_is_an_ERROR_verdict_not_a_quiet_one` when the check is removed; plus a test that a build failure is an ERROR verdict. Known differences, not fixed: a gate policy that RAISES is now a Deny naming the plug-in (the old path escaped to ERROR); an argument literally named `prims` gives a different TypeError text; the model's `run_check`/git calls now run through `Primitives.run_process` (new process group, whole tree killed on exit/timeout, pipes drained up to 5 s after a timeout); a `Task` built directly with a blank `repo`/`base` or a control character now fails config validation (an ERROR verdict); `python -m overmind.lanework` imports the module a second time through `task_executor` (not run end to end).
- NOT done: the session `fork` tool is not offered to a task (no `fork` plug-in in the task pipeline; `run_task` never passed `fork=`); the pipeline's `on_stop` is never called by `run_task`; `max_steps` in the config is a placeholder (`run_task` passes it to `run_agent` itself); `Workspace`'s own tracked/writable checks and the gate's still duplicate each other; chokepoint is not armed in-process (a task runs in the orchestrator's process).

## 0.14.30 (docs: ROADMAP rows R1-R3 for the slice 3 follow-ups, 2026-10-30; provisional number)

- Added: three rows in ROADMAP section 4 for what OverMind#177 listed as not done (close-on-EOF and fork child service set run not read; `open_services` BaseException leak; `--openers`/`--registry` argv IndexError), each with its file reference. PM asked for them in OverMind's own ROADMAP. No code changes.

## 0.14.29 (A3 P3.4: the harness opens the services a session declares, 2026-10-30; provisional number)

PM ruling 2026-10-30: option A. `API_VERSION` and `schema_version` stay 1.
- **`SessionConfig.services`** (optional; absent means none, and an old config loads and round-trips with no `services` key): `[{name, kind, options}]`, names unique. `spawn(openers="module:attr")` names the kind -> opener table (default `overmind.harness.services:OPENERS`, empty; `overmind.default_registry:OPENERS` has `mcp-stdio` with `command`, `args?`, `env?`, `cwd?`, absolute `cwd`, unknown keys refused). Like the registry, the table is an orchestrator argument and never part of the config.
- **The session child opens them** (`services.open_services`) inside `harness_owned()` AFTER the chokepoint is armed and BEFORE `load_pipeline` (a plug-in reads its service's tools at construction), all or none, and closes them in reverse on every exit path including a refused load.
- **Refused at load:** a plug-in declaring a service the config does not open; a configured service no plug-in declares; an unknown kind; an opener that raises; a name already registered.
- **`call_service` checks the declaration:** `allowing(call, services)` carries the services the plug-in OWNING the allowed call declared, `call_service` refuses any other (fail closed: the default is none), cleared with the allowance for hooks.
- Evidence: `tests/test_harness_services.py` (21, including real child processes: close on stop, on a refused load and on a factory that raises) and two tests in `test_default_registry.py` (a real session opening the stub MCP server through `mcp-stdio` with the chokepoint armed and no violation; skipped without the `mcp` package). Mutations, each red on named tests: declaration check off; services of ALL plug-ins allowed (first version survived: the second plug-in owned no tool; test fixed); declared-but-unconfigured unchecked; configured-nobody-declares unchecked; never closed; opened after the plug-ins; partial open not rolled back; a duplicate name leaked; closed in open order; empty `services` key emitted; duplicate service name accepted; `cleared()` keeping the services; `allowing()` not restoring them. Review (Sonnet) found no defect; it found test gaps, now closed: a hook inside an allowed call has no services, services restored after an effect raises, close on a raising factory. Existing tests changed: the `call_service` control passes its services, the registry `mcp` test configures the service, the import allow-list gains `services -> config` and `session_main -> primitives, services`.
- Behaviour change: a plug-in that registers its own service in its factory with no `services` entry is now refused at load (fail closed; intended).
- NOT done: no test of close on stdin EOF or of a fork child's per-tool service set (read, not run); an opener that raises BaseException leaks its half-opened service; `get_service`/`register_service` remain plain functions a hostile plug-in can call (the stated accidental-bypass limit); `--openers` as the last argv token raises IndexError like `--registry`; the opener table is one orchestrator-trusted module (a kind cannot be added by config); an MCP service can only be stdio; no restart or health check of a service that dies mid-session; `run_task`/`dispatch` still `GatedExecutor`; child fork pipelines still get no `on_session_start`/`on_stop`.

## 0.14.28 (A3 P3.4: the default registry and factories that declare their needs, 2026-10-30; provisional number)

Design note (PM approved option A with three conditions, 2026-10-30):
- **Factory contract, API_VERSION stays 1.** `factory(config)` works exactly as before (tested with a v1 factory). A factory gets `factory(config, ctx)`, `ctx: BuildContext` (`plugin_api`: `built`, the plug-ins it named, and `earlier`, the names before it in the config), only if its second positional argument is REQUIRED or it carries a `requires` mark; so an old `def f(config, strict=False)` is still called with the config alone (review-found). Anything that accepts neither form is refused naming the fix. A plug-in author's `API_VERSION` and `Declaration` are untouched.
- **Needs are declared, not positional.** `@requires("gate", "ledger")` (or `requires(lambda config: (...))` for a need that depends on the config) in `harness.registry`. `load_pipeline` builds in dependency order, passes `ctx.built` holding ONLY the plug-ins named, and runs hooks in CONFIG order (unchanged). A need not in the config, a cycle (including a self-need), a v1 factory that declares a need it cannot receive, a repeated name and a bad signature are each refused, with a negative control.
- **Nothing accepted is ignored.** `overmind.default_registry:REGISTRY` (a flat module; `spawn(registry=...)` names it): `ledger`, `gate` (declarative `policies` list: `deny-unless-declared`, `forbid-tools`, `no-self-merge`, `require-precondition`, `workspace-confined`; `AllowSenders` is absent on purpose), `workspace-tools`, `fork` (needs gate, ledger and any `shared`), `mcp` (needs a service the harness opened). An unknown policy type, an unknown key anywhere, or a wrong type is an error at load.
- The gate is built on the ledger plug-in's ledger with `LedgerPlugin.facts()` as its facts, so `executed_tools` is read live; `GatePlugin.gate` is new.

- Review-found and fixed: the context reaching an old factory's optional argument; `fork` before `ledger` in the config loading and failing only at the first fork call (now refused at load via `ctx.earlier`); relative roots; `forbid-tools`/`no-self-merge` with an empty list (silent no-ops) now errors; the unknown-keys test did not reach every entry.
- Evidence: 28 tests (loader and registry, a fork run through a registry-built pipeline with `run_agent`, and a real spawned session that loads the registry with a fork). Mutations, each red on named tests: config order instead of dependency order; missing need unchecked; cycle unchecked; v1 factory with a need accepted; ctx given everything built; every factory given ctx; unknown policy type ignored; unknown keys ignored; gate facts not live; optional second argument given the context; fork-after-ledger unchecked; relative root accepted; empty forbid-tools / merge_tools accepted.
- NOT done: `workspace-tools.root` and a gate `workspace-confined.root` are separate config values, nothing ties them together; `mcp.service` is any registered service (no allow-list); the config is trusted (the orchestrator writes it). `lanework.run_task` and `dispatch` still build `GatedExecutor`; the session child does not yet open `Declaration.services`, so `mcp` loads only if a service was registered in the process (slice 3); `workspace-tools` takes a `Task` and root in its config (lanework writes it at P3.6); the policy list has no `extra_policies` for the fork.

## 0.14.27 (docs + probe: claude-peers restore test, 2026-10-30; provisional number)

- Added: `docs/CLAUDE-PEERS-RESTORE-TEST-2026-10-30.md` and `probe/peers_restore.py`: a scratch claude-peers broker (port 7897, scratch DB) started from its start command, two real MCP servers, one message each way, PASS; the live broker on 7899 untouched. Not verified: a real Claude session with the dev-channels flag and the handler record, broker auto-start, a restore onto the live DB. No code under `src/` changes.

## 0.14.26 (A3 P3.4: run_agent on the pipeline, 2026-10-30; provisional number)

- Changed: `run_agent` can drive a `harness.pipeline_executor.PipelineExecutor` (it always could: the executor is `GatedExecutor`-shaped). New: `PipelineExecutor(pipeline, gate, fork_plugin=...)`; when it carries a `ForkPlugin`, `run_agent` binds the turn (`ForkPlugin.bind`) and submits the `fork` call through the pipeline instead of `execute_fork`, so the child pipeline and the absorb into the parent ledger happen in the plug-in. `fork=` must then equal `ForkPlugin.config` (new property) or `run_agent` raises. The `GatedExecutor` path is untouched.
- Evidence: differential tests, same scripted client through `GatedExecutor` and through the pipeline: a fork run (same final text, stop reason, parent ledger rows with lineage, same fork summary) and a plain run with a denied call. Mutations, each red on a named test: bind skipped, pipeline fork path off, config mismatch unchecked, forks not recorded, executor/plug-in gate tie unchecked (review-found: `PipelineExecutor` now refuses a gate that is not the fork plug-in's; `ForkPlugin.gate` is new). Review also found the new tests sat after the `__main__` guard; moved.
- NOT done: no production caller uses it yet (`lanework.run_task` and `dispatch` still build `GatedExecutor`); default registry; declared-service opening/enforcement; `LedgerPlugin.facts()` into the gate.

## 0.14.25 (A3 P3.4: the MCP plug-in, 2026-10-29; provisional number; stacked on #172)

- Added: `mcp_plugin.McpService` (what the HARNESS holds: opens an `McpToolSource` inside `harness_owned()`, its loop thread marks itself harness-owned first, per MEASUREMENTS s38) and `McpPlugin` (holds only the service NAME and the server's tool schemas; each tool's effect is `prims.call_service`). `McpToolSource.on_thread_start` (new optional hook, default none). `harness.services` (register/get a service by name) and `Primitives.call_service`, which refuses unless a call is allowed on this thread.
- Evidence: the spec's first pipeline-only fixture (an `on_model_output` hook calling its declared service directly is refused; no audit event fires for it, the refusal is the only guard); a child process with the chokepoint ARMED opens a real MCP stdio session (stub server), calls a tool through the plug-in and closes with 0 violations, and the same session opened unmarked is a violation (known-bad). The armed tests need the `mcp` package and skip without it. `call_service` also refuses a tool other than the allowed call's own (review-found: an effect could reach another tool on the same connection); whether the service is in the plug-in's declared `services` is NOT enforced. Known-bad armed tests: unmarked session, and open marked but loop thread unmarked (a `process` violation). Mutations, each turning a named test red: `call_service` not gated, tool not matched to the allowed call, `open()` not harness-owned, loop thread unmarked. `close()` was tried inside `harness_owned()` too and no test needs it, so it is not wrapped.
- NOT done: `run_agent` still uses `GatedExecutor`; the plug-in and any service are not in the default registry and nothing opens a declared service from `Declaration.services` yet (the orchestrator registers one by hand); `expect_channels`/inbound notifications are not exposed through the plug-in; other `mcp` versions and POSIX unmeasured.

## 0.14.24 (A3 P3.4: the fork plug-in, 2026-10-29; provisional number)

- Added: `fork_plugin.ForkPlugin`, fork-and-curate as a plug-in. Its `fork` effect runs the existing fork loop over a CHILD PIPELINE built from the parent's loaded plug-ins: the gate and ledger plug-ins rebuilt as `run_fork` rebuilds its gate (parent policies + extras + `ForbidTools(fork)`, facts that grow with the child ledger, a ledger of its own), plus the same `shared` plug-in instances the parent runs. Nothing is loaded and no `declares()` runs inside the parent's allowed `fork` call: declarations are snapshotted at construction and passed to the child `Pipeline` (new optional `declared=`). The child's hooks run with the allowance cleared, so a hook that reaches for a primitive is refused there. The plug-in absorbs the child ledger into the parent's (with lineage) in `on_tool_outcome`, and must come after the ledger plug-in (it raises, visibly, if not).
- Added: `harness.pipeline_executor.PipelineExecutor`, a `GatedExecutor`-shaped view of a `Pipeline` so `run_agent` can drive one (used by the fork's child loop; its `tools` are stubs that refuse a direct call). `Pipeline.tool_names`. `fork.run_child` split out of `run_fork` (no behaviour change; the existing fork tests are unchanged).
- Evidence: a differential test (same child ledger rows, summary and absorbed lineage as `execute_fork` through `GatedExecutor`); `ForbidTools(fork)` still refuses a fork's fork; the spec's fork fixture (a rogue hook in the child pipeline is refused its primitive). Mutations, each turning a named test red: `declared` ignored, `cleared()` not clearing the allowance, `ForbidTools` dropped, absorb dropped, binding kept after a denied fork, gate/ledger mismatch unchecked, absorb target not matched to this fork. Review-found and fixed: a denied fork left its binding for the next call; the gate given could differ from the gate plug-in's; a misordered ledger could attach a fork to an earlier fork's entry; the child ledger was absorbed even if the result had been redacted.
- NOT done: the parent's `fork` call still goes through `execute_fork`/`GatedExecutor` in `run_agent` (the loop must call `ForkPlugin.bind` before submitting a `fork` call once it drives the pipeline); the plug-in is not in the default registry; `LedgerPlugin.facts()` is not wired into the child gate (its facts are `ForkFacts` over the parent gate's); the spec's service-primitive fixture; MCP plug-in.

## 0.14.23 (A3 P3.4: the workspace-tools plug-in, 2026-10-29; provisional number)

- Added: `workspace_plugin.WorkspacePlugin`, the six `lanework.Workspace` tools (`list_files`, `read_file`, `search`, `write_file`, `replace_in_file`, `run_check`) as a plug-in. `Workspace` takes optional effect primitives: with them its processes (`git`, the task's check) run through `run_process` and its writes through `write_file`; without them it is unchanged, so `GatedExecutor` callers are untouched. Policy stays `WorkspaceConfined` on the gate plug-in; this plug-in has no opinion.
- Changed (primitives): `write_file(..., parents=False)` can create missing parent directories inside its frame (a `mkdir` outside one is a chokepoint violation); `run_process` decodes output itself (utf-8, replace) instead of text mode, so no newline translation and no decode error on non-UTF-8 output.
- Evidence: a child process with the chokepoint ARMED runs all six tools through the plug-in with 0 violations, and the same write done directly is a `file-write` violation.
- NOT done: `run_agent` still uses `GatedExecutor`; the plug-in is not in the default registry (its config is a `Task`, written by lanework at P3.6); `read_file`/`list_files` read the tree directly (reads are not primitives); fork and MCP plug-ins follow.

## 0.14.22 (A3 P3.4: the ledger plug-in, 2026-10-28; provisional number)

- Added: `Plugin.on_tool_outcome(ctx, PipelineOutcome)`, an eighth, observe-only hook (PM ruling 2026-10-28; `API_VERSION` stays 1; spec section 2 table row added). It sees every submitted call, denied ones included, with a private frozen copy; its return value is ignored; a raising observer is recorded in `Pipeline.observer_errors` (capped at 100, then counted) and shown by `Pipeline.stop` under the reserved key `<observer-errors>`. An uncopyable result reaches observers as its `repr`.
- Added: `harness.ledger_plugin.LedgerPlugin`, `gate.Ledger` as a plug-in; a differential test shows it writes the same rows as `GatedExecutor`. `PipelineOutcome` moved to `plugin_api`.
- NOT done: `run_agent` still uses `GatedExecutor`; the plug-in is not in the default registry; workspace-tools, fork and MCP plug-ins follow. `error` is raw exception text, as before.

## 0.14.21 (A3 P3.3: the chokepoint, 2026-10-28; provisional number)

- `overmind.harness.chokepoint` (the dynamic layer: one audit hook, armed once and never disarmed, default deny for process, network, file-write and `ctypes.dlopen` events outside a `primitive_frame` or a harness-owned frame; a violation is reported and the process exits with code 4), `static_scan` (the static layer: the direct routes to I/O in a plug-in module, imports of another plug-in's tool module, and of harness internals) and, in `primitives`, `harness_owned()` / `mark_thread_harness_owned()` (the harness's own I/O; `cleared()` clears the mark so plug-in code never runs under it). `session_main` arms the hook first, before any registry or plug-in is imported, with bytecode writing off; `SessionHandle.violations` and `SessionViolation` report it. Nothing else calls `spawn` yet, so only a spawned session is affected.
- Measured first (MEASUREMENTS section 38, Windows / 3.15.0 only): an audit hook cannot be removed; the events the spec names are the ones the routes raise; harness-owned marking is feasible for a real MCP session but is not built for MCP yet (P3.4). Review-found and fixed: events an accident could reach with no violation (`sqlite3.connect`, `socket.sendto`, `os.startfile`, `webbrowser.open`, `os.kill`, `os.utime`), `import os.path` not binding `os` in the scan, BOM/`# coding:` source read wrongly, a `BaseException` from the report skipping the stop, `exec*`/`spawn*` matched by prefix, `import overmind.harness` reaching every internal, and a session that passed `loaded()` then violated (the handle now exposes `violations` and `StopResult.violations`; exit code 4 with no report is a `SessionViolation`). Accepted false stops and unmeasured event names are listed in `chokepoint.py` and MEASUREMENTS section 38. Tests: the spec's rogue plug-in fixtures, each caught by exactly one layer (4 dynamic-only, 1 static-only, 2 pipeline-only, in child processes), and the spec's five mutations each turn exactly the predicted test red. **Not built:** the fixture whose `on_model_output` calls a declared service directly (service primitives do not exist yet, P3.4). Not closed: a plug-in thread can still read fd 0 and consume a `stop` command, and code that reads the nonce from the child's frame can forge an event; both need a hostile plug-in, outside the spec's stated limit.

## 0.14.20 (A3 P3.2b: one harness process per session, 2026-10-28; provisional number)

- `overmind.harness.session` (`spawn(config) -> SessionHandle` with `loaded()`, `events()`, `stop()`), `session_main` (the child: reads the config from stdin, builds and starts the pipeline, reports on a protocol channel that is a dup of the real stdout taken before anything runs, so a plug-in cannot print or forge an event) and `registry` (the default plug-in registry, empty until P3.4). The child gets an allowlisted environment, not the parent's; `stop()` kills a wedged child's whole tree. `LoadedManifest` gains `to_dict`/`from_dict`; New `proctree.ProcessTree` contains a process and its descendants (a Windows Job Object with kill-on-close made right after start, `killpg` on POSIX), used by `spawn` and by `run_process`: a clean `stop()` no longer leaves a plug-in's child running, which `taskkill /T` cannot reach once the parent has exited. Every protocol event carries a per-session nonce and the parent drops the rest (`rejected_events`); an unserialisable plug-in record costs only that plug-in its record; a session that never reports is killed when `loaded()` times out. Not closed (P3.3): stdin is shared, so a plug-in thread can read fd 0 and consume the stop command, and code that reads the nonce out of the child's frame can still forge. Nothing calls `spawn` yet and the audit hook is not armed (P3.3 arms it at the top of `session_main.main`), so no behaviour changes. Plan P3.2b.

## 0.14.19 (A3 P3.2: the plug-in pipeline, 2026-10-28; provisional number)

- `overmind.harness.plugin_api` (the seven hooks and their closed result types; `NoOpinion` added for `before_tool_call`), `primitives` (thread-local `allowed_call` and `primitive_frame`; `write_file` and `run_process` refuse unless a call is allowed on that thread), `pipeline` (`Pipeline`, `load_pipeline`: config order, `Gate.decide` semantics for `before_tool_call`, hooks fail closed, the whole pipeline refused for a missing/mismatched plug-in or a different `api_version`) and `gate_plugin` (today's `Gate` as the first plug-in, decisions passed through unchanged). Nothing calls the pipeline yet (`run_agent` still uses `GatedExecutor`), so no behaviour changes. Plan P3.2. `declares()` is called once, with the allowance cleared, and snapshotted; every hook gets its own copy of the call and the effect runs on a pristine copy (what was decided is what executes); `run_process` requires an explicit `env` and kills the whole process tree on timeout; the manifest hash covers every class file in the plug-in's MRO. **Not in this piece:** service primitives (so the spec's first pipeline-only fixture, a model-output hook calling a declared service, is not built), hook timeouts, and binding a primitive's arguments to the allowed call's (an allowed effect may write any path or run any argv it is given).

## 0.14.18 (A3 P3.1: SessionConfig and LoadedManifest, 2026-10-28; provisional number)

- `overmind.harness.config` (`SessionConfig`: strict, refuses an unknown `schema_version`, unknown or missing fields and wrong types, `true` is not a number) and `overmind.harness.manifest` (`LoadedManifest`, `source_sha256`, `compare`: every difference, not the first). Pure data, stdlib only; nothing calls them yet, so no behaviour changes. `tests/test_import_direction.py` now scans the `harness/` subpackage too. Plan: `docs/superpowers/plans/2026-10-28-phase3-harness.md` P3.1.

## 0.14.17 (A3 plan and the sandbox policy, 2026-10-28; provisional number)

- docs only: `DESIGN-PROPOSAL.md` 7.5 records CireSnave's 2026-10-28 ruling on section 7's questions 1-3 (agent-generated commands only in a sandbox; anything with effects outside one only from a pre-defined list), with what exists today (AntSpawn is a real crate with two certified launchers; the sandbox seam is plan step P3.7). `docs/superpowers/plans/2026-10-28-phase3-harness.md` plans ROADMAP A3 (his 2026-10-25 "Build the harness/plug-in API") as PRs P3.1-P3.7; nothing is built. ROADMAP rows A3, C2, D9 updated. No code change.

## 0.14.16 (CireSnave-asleep rulings recorded, 2026-10-25; provisional number)

- docs only: `ROADMAP.md` section 6 records the PM's rulings of 2026-10-25 on 11 of the 15 audit calls, A10 and D9 only for their `CLAUDE.md` half (A3 defer, B3 no-go, D6 free-tier retry first, E1 read docs, E4 16k, E5 no, E6 skip, E7 to synapse, F1 MIT OR Apache-2.0 in agentlife); B7, C2(a,b), D5, A5 stay CireSnave's, as do D5 and the dispatch-wiring half of D9. `MEASUREMENTS.md` section 37 holds the E1 docs reading (Cloudflare and OpenRouter publish a daily number; Groq, Gemini, NVIDIA: none readable). agentlife#175 opened for F1. No code change.

## 0.14.15 (docs: statements the code contradicts, 2026-10-24; provisional number)

- docs only, from the spec-to-roadmap audit (ROADMAP 6.H, OverMind#162): `ARCHITECTURE-LAYERS-SPEC.md`, `DESIGN-PROPOSAL.md` (status line and 7.4 `docs_only`, built), `RESTART-TOOL-DESIGN.md` (built and moved; the carried-over flags; installed), `LOCAL-MODEL-DISPATCH-DESIGN.md` and the Lightbulb checklist (merged in #91, pre-#151 line numbers), `README.md` (nine backends), `MEASUREMENTS.md` (dated addenda, results unchanged), `docs/LANE-LAUNCH-POLICY.md`, `docs/PILOT-OVERMIND-LANE-CONFIG.md`, and a note on the fork-and-curate plan. Each correction cites its code. Not changed, because the code cannot settle them from here: RESTART-TOOL-DESIGN 11.1 (the re-run hold) and 12.11 (first fetched-approval relaunch). No code change.

## 0.14.14 (spec-to-roadmap audit, 2026-10-24; provisional number)

- docs only: `ROADMAP.md` section 6 adds every open, held or done item found in the 18 spec/design docs that the roadmap did not carry (55 rows; 15 need a CireSnave call). Corrects the M8 row (phases 1-3 merged, agentlife#123/#124/#126) and the open-PRs row (#161). No code change; no new row is started here.

## 0.14.13 (ROADMAP row 6b steps 2-3: vault residue gone, 2026-10-24; provisional number)

- docs only: `WITH-SECRET-REQUESTER-ALLOWLIST-DESIGN.md` removed here; it moved byte-identical to `docs/` in `ciresnave/consent` (consent#20). Sweep of `git ls-files` for `with-secret`/`user-request`: what remains are callers (`probe/`, `src/overmind/providers.py`, their tests, README) and `ARCHITECTURE-LAYERS-SPEC.md`, which describes the move itself. No code change.

## 0.14.12 (ROADMAP row 6b: finish the vault move, 2026-10-24)

- docs only: `ROADMAP.md` row 6b orders the rest of step 6 (the code already lives in `ciresnave/consent`; what remains here is the requester-allowlist design doc and its references). No code change.

## 0.14.11 (advisory CodeRipper portfolio check, 2026-10-24)

- CI: `portfolio` job calls `ciresnave/coderipper`'s reusable `portfolio.yml` pinned to `c665210`. Advisory only (CireSnave 2026-10-23): not a required check, no rule silenced. Baseline findings become ROADMAP rows, one per failing rule.

## 0.14.10 (Synapse cutover G5/G6 design note, probe MCP SDK 1.32.0, 2026-10-22)

- `docs/SYNAPSE-CUTOVER-G5-G6-DESIGN.md` (design only, nothing run): G5/G6 are mostly built in agentlife (relay as `agentlife-launcher`, pilot dev-channels records); remaining gap is tests against the real approval records. PM ruled: keep the relay, no replies, one scratch-home send first.
- probe: `@modelcontextprotocol/sdk` 1.31.0 -> 1.32.0 (folds dependabot #156; probe only, no runtime change).

## 0.14.9 (pyright in CI + compile-time audit group5, 2026-10-19)

- **CI: a `types` job runs pyright** (`[tool.pyright]` in `pyproject.toml`): `basic` over `src`, `strict` for `gate.py`. Baseline before this change was 30 errors in 7 files; all fixed with annotations, one real typing gap (`StaticFacts` keyed by a tuple but typed `dict[str, ...]`), and three `pyright: ignore` on `agent.py`'s lazily imported fork names (bound by the `fork is not None` guard, which pyright cannot see). No behaviour change.
- **gate: `requires_vouched_sender` is now a required `Policy` member**, read directly and checked when a `Gate` is built (`TypeError` for a missing, misspelt or non-bool flag). It used to be `getattr(policy, ..., False)`, so a per-sender policy that misspelt it silently skipped the unvouched-sender refusal. Every in-repo policy declares it; a custom policy must too (**breaking for out-of-tree policies**).
- **providers: only a local provider may take its address from an env var** (`Provider.__post_init__`), the address must be an http(s) URL with a host and no `user:pass`, and a local provider's real key is sent only over https or to loopback, never in cleartext to an env-supplied host. Severity: latent for the shipped table (`rig` ignores its key), real for anyone who sets `OVERMIND_RIG_API_KEY` and points `OVERMIND_RIG_BASE_URL` at a remote http host.
- **lanework: `Task.from_json` type-checks every field** (`fetch: "false"` was truthy) and refuses a `repo` or `base` that is empty, option-shaped (leading `-`) or contains whitespace or control characters; `git worktree add` now ends options with `--` before the base. Argument-injection class; the task file is operator-written, so severity is low.

## 0.14.8

- `docs/LAUNCH-ON-MESSAGE-DESIGN.md` (design only, nothing run): OverMind's part in replacing claude-peers with Synapse. Finding: OverMind runs no subscriber (the AgentLife `agentlife-launcher` service polls and applies the policy). Message shapes, needs from Synapse/AgentLife/CireSnave, 12 failure modes (F4: a launched lane can lose its first pushes), 5 options with a recommendation, 8 pilot measures. `LANE-LAUNCH-POLICY.md` section 1 corrected: the bearer role is `agentlife-launcher`, and Synapse's `epoch` is built.

## 0.14.7

- `probe/package-lock.json` committed (npm) and no longer ignored, so `probe/`'s one dependency (`@modelcontextprotocol/sdk` 1.31.0) resolves reproducibly (CodeRipper SUP-001). No code change.

## 0.14.6

- `rig` provider (local, address from `OVERMIND_RIG_BASE_URL`, off until set) and `Provider.local` replacing the `key == "ollama"` checks; `probe/rig_probe.py` (context ladder with clip detection, tool-call verdict, decode rate) for the multi-GPU box. Measured: Ollama 0.40.4 silently clips an over-context prompt and reports the clipped count (`LOCAL-MODEL-DISPATCH-DESIGN.md` 5a). `probe/daily_limits.py` and `probe/p1_bench.py` use `.local` instead of the `ollama` name (a `rig` task gets the local timeout and token budget). No behaviour change for existing providers.

## 0.14.5 (docs only)

- `docs/PILOT-OVERMIND-LANE-CONFIG.md`: the exact `overmind.mcp.json` and `overmind.launch.json` `launch_args` for the Synapse pilot (from `synapse@519bd52` runbook section 3), plus a code read of `lane-restart` (`agentlife@e609da5`) answering the runbook's open question: `--mcp-config` and the channels flag are on the carry-over allowlist, but a restart rebuilds the spec from the state file, so a spec-only edit is lost and a hand launch (whose `SessionStart` re-records `launch_args`) is required; the runbook's rollback has the same gap. Also flags `RESTART-TOOL-DESIGN.md` line 241 as stale. Proposal only; nothing was run or written to `.lane-state`.
- `ROADMAP.md` section 4: the stale row "Issue #110 and the `git grep -c` over-deny" now says #110 is done (agentlife#115, 0.16.5, merged 2026-10-16T18:20Z) and that the over-deny has no record.
- This version also covers the already-merged vault-allowlist design (#149, `WITH-SECRET-REQUESTER-ALLOWLIST-DESIGN.md`, now `docs/` in `ciresnave/consent`), which merged without a version bump.

## 0.14.4 (docs only)

- `docs/LANE-LAUNCH-POLICY.md` section 3: `model-not-pinned` is `refused`, not `failed` (PM ruling 2026-10-16: terminal, retrying cannot help; AgentLife already answers `refused`). The old text's alarm (three attempts then `unreachable`) goes with `failed`; no rule replaces it; section 6 now lists the missing alarm sink as an open gap owned by the AgentLife service. New section 3a maps every outcome of AgentLife's `lane-restart start --json` (`started|already-running|refused|failed|dry-run`) to section 3, including `disk-floor`, which `main.rs` emits directly, each row with its agentlife ref (`1df1b98`); rows AgentLife emits that the policy does not name are marked. Spec only; nothing was run.

## 0.14.3 (docs only)

- `docs/LANE-LAUNCH-POLICY.md` section 6 and rule 7: board 216 is ruled. CireSnave, verbatim: "216: yes"; the breakdown below is the PM's record of that ruling. Soft-stopped roles (idle/waiting shutdown, task-boundary restart, crash) are launchable on mail; hard stop, hold and unclassified are `refused: no-grant`; conditions unchanged (spec only, sonnet, allowlisted signed senders, caps, ledger). The last-stop classification input is not built, so the service still refuses every role until it exists. Spec only; nothing was run.

## 0.14.2 (docs only)

- `docs/SOAK-RESTARTTEST-END-REPORT.md` and the ROADMAP rows: the restarttest soak (board 175) ended 2026-10-15T18:52Z. 435 sent, 435 seen, 0 tool_use, 0 compactions, daemon unchanged. Not a clean soak: one `auth_failure` line (the synapse lane's own curl, their statement), the compaction bound is untested and the weekly-limit delta is unmeasured.

## 0.14.1 (docs only)

- `docs/LANE-LAUNCH-POLICY.md`: OverMind's policy for lane launch on message (Synapse signals, OverMind decides, AgentLife's service implements): decision order, dedupe key `(signal_id, attempt)`, model pin, rate caps, named refusals, durable outcome store, the tests the service must pass, and what is not decided (consent for an unattended launch; `launch_wait` unmeasured). Spec only; nothing was run.

## 0.14.0

- **Breaking: provider tokens are read from the process environment only, and a missing one is an error.** CireSnave moved every provider token out of the Windows User environment into the `with-secret` vault (2026-10-15), so a process holds one only when launched `with-secret NAME --reason "..." -- <command>` (one secret per invocation). `read_secret` no longer consults the registry. New `require_secret(name)` and `SecretNotSet` (a `ProviderError`, so `RoutedClient` skips the provider): the message is `NAME not set: run via with-secret NAME --reason "..." -- <command>`.
- `ProviderClient` no longer sends the placeholder bearer token `unused` for a hosted provider: no token, no request. Only `ollama` (a local server that ignores the header) keeps it.
- **One provider = one secret.** `probe/provider_probe.py` takes the provider(s) to probe (`groq|nvidia|openrouter|google|cloudflare`; none is a usage error, not "all"), reads only their tokens and exits 2 naming every missing one before any request. `probe/compliance_api.py` and `probe/nvidia_entitlement.py` exit 2 with the named error and no longer import `winreg`. `probe/daily_limits.py` reports the named error in its status. `CLOUDFLARE_ACCOUNT_ID` is read from the environment, else discovered through the API (it is not a secret).
- README: how to run each probe through the vault; `tests/test_secrets.py`; `tests/test_providers.py` and `tests/test_quota.py` set dummy tokens in `setUpModule`.
- Not measured: nesting two `with-secret` calls in one command (needs two Windows Hello approvals). From the source only: the child inherits the parent environment plus the one secret, so the outer secret survives into an inner `with-secret`.

## 0.13.6

- **Breaking for anyone who invokes these from OverMind: `tools/spdx.py`, `tools/preflight.py`, `tools/gate_fleet.py`, `tests/test_spdx.py`, `tests/test_gate_fleet.py` and `.github/workflows/gate-fleet.yml` are deleted** (OverMind split step 7a, PM ruling 2026-10-14). They live in `ThinkersJournal/licence-tools` 0.1.0 (`main` `3ce26593`) with history kept; command lines are unchanged there. The daily six-way fleet comparison now runs from that repository.
- `.github/spdx_gate.py` stays (this repository's own deployment). Its `COPYRIGHT_EXPECTED` loses the four basenames of the deleted files (a constant, which the fleet does not compare).
- `probe/p1_bench.py` loses its fourth task, `max-of-nothing` (it planted a bug in `tools/gate_fleet.py`). Recorded results in MEASUREMENTS sections 27, 30 and 32 stand; they were taken at earlier commits.
- New `tests/test_p1_bench_tasks_exist.py` so a bench task whose file left the tree fails a test instead of crashing the probe.

## 0.13.5

- CI hygiene: `.github/CODEOWNERS` (`* @ciresnave`) added, satisfying WSP-001 (portfolio triage, PM ruling 2026-10-14). No behaviour change.

## 0.13.4

- Docs only: `ROADMAP.md` added (in-flight work, fleet-gate coverage, the OverMind split with each step marked RULED or UNRULED, ties to `PORTFOLIO-ROADMAP.md`). No code change.

## 0.13.3

- `gate-fleet.yml` now compares `consent`'s `.github/spdx_gate.py` too (the fifth deployment; the trigger `gate_fleet.py` names). The wiring control, the planted-divergence control and the final comparison all take five repositories. Measured before the change: consent `62b1788` agrees with OverMind `ca9e208`, kiss-ref, vulkane and synapse at their `origin/main` (25 functions, 42 case-tuples each). `tests/test_gate_fleet.py` gains `TestWorkflowCoversTheFleet`, which reads the workflow so a deployment missing from it fails a test. No tooling moved.

## 0.13.2

- CI only: every GitHub Action in `ci.yml` and `gate-fleet.yml` is pinned to a release commit SHA (PM pin patch 2026-10-14). No code change.

## 0.13.1

- `ARCHITECTURE-LAYERS-SPEC.md` 5.4: steps 5 and 6 are marked done, with the merged SHAs (`57fae94`, `56764a2`; consent `45a6856`). Docs only, no code change.

## 0.13.0

- **Breaking: `crates/user-request` and `crates/with-secret` are deleted from this repository** (ARCHITECTURE-LAYERS-SPEC 5.4 step 6). Both live in [`ciresnave/consent`](https://github.com/ciresnave/consent) now (one repo, two crates, history kept); `ciresnave/consent`@`45a6856` (0.12.0) was verified blob-identical to this repo's `57fae94` apart from the two crate manifests (the root workspace files differ too; they are deleted, below), `user-request` 0.12.0 is published on crates.io, and `C:\Projects\.claude-hooks\user-request.exe` and `with-secret.exe` were installed from that build and smoke-tested (the `.pre-0.12.0.prev` binaries are kept). `with-secret` is not published. Anyone who depended on either crate by path takes `user-request` from crates.io instead.
- Also gone, with the code they describe: `WITH-SECRET-DESIGN.md`, `docs/WITH-SECRET-RUNBOOK.md` and `docs/superpowers/plans/2026-10-01-with-secret.md` (byte-identical copies are in `ciresnave/consent`); the root `Cargo.toml`/`Cargo.lock` (no Rust remains here); the CI `rust` job; `tests/test_version_lockstep.py` (it only compared pyproject with the Cargo workspace, which is gone: `pyproject.toml` is now the single version).
- `probe/desktop_grade.py` reads the runbook at its pinned `REF` (`3bf513f`), so it is unaffected.
- README points at the new home.
- **Required CI contexts:** `rust (ubuntu-latest)` and `rust (windows-latest)` no longer exist; the PM removes them from branch protection just before merging this PR.

## 0.12.0

- **Breaking: `crates/lane-restart` and `crates/lane-state` are deleted from this workspace** (ARCHITECTURE-LAYERS-SPEC 5.4 step 5). Both live in the agentlife repo now (two crates); `lane-restart.exe` 0.12.15 is installed from there and was smoke-tested by a real `lane-restart start`. Anyone who depended on either crate by path takes `lane-state` from crates.io instead.
- `with-secret` takes `lane-state` 0.12.15 from crates.io (`[workspace.dependencies] lane-state = "0.12.15"`, no path). It carries its own number, not this project's, so `tests/test_version_lockstep.py` no longer pins it to the workspace version; it now asserts the dependency has no `path` and no workspace member is `lane-state`.
- Workspace members are `user-request` and `with-secret`. Step 6 (move those two and delete the `rust` job) is separate.
- Checked on this branch: `cargo fmt --check`, `cargo clippy --workspace --all-targets -- -D warnings`, `cargo test --workspace`, and the Python suite (556 tests, 4 skipped), on Windows only.

## 0.11.2

- `pyproject.toml` (the Python `overmind` package) was 0.7.2 while the crates were 0.11.1; it is now in lockstep, and `tests/test_version_lockstep.py` fails CI when pyproject, `[workspace.package] version`, the `lane-state` pin or a member's `version.workspace` differ (one number per project). No code change.
- probe: `@modelcontextprotocol/sdk` 1.27.1 -> 1.31.0 (dependabot #126; `probe/` is a dev-only TypeScript harness, nothing shipped depends on it). CI never runs the TS probes, so the bump was measured by hand: `probe/ts-client.ts` fallback and specific modes against `probe/fam-push-server.ts` under bun at 1.27.1 and at 1.31.0 give identical results (fallback surfaces 2 notifications, the control and the subject; specific surfaces 1). `ts-client.ts` no longer hard-codes the SDK version in its header; `MEASUREMENTS.md` rows 42-43 stay at 1.27.1, the version they were measured at. No code change.

## 0.11.1

- `lane-state` is publish-ready (not published): crate metadata (readme, keywords, categories, `rust-version = "1.95"`, both licence texts and a README with the honest scope inside the crate), and `lane-state` is a `[workspace.dependencies]` entry carrying both `version` and `path`, so `lane-restart` and `with-secret` name it by version once packaged. `tests/publish_ready.rs` pins all of it. No code change.

## 0.11.0

- lane-restart: a restart is now a stop then a start, each usable alone (spec 8b; agentlife's extraction note, three seams). New public API, `lane-restart.exe` unchanged:
  - `launch::LaunchSpec` (a lane described by role, name, cwd, permission mode, remote control and launch flags, `From<&LaneState>`) with `launch_argv` and `prepare_launch` (every check before anything is killed or spawned); a restore has a roster entry, not a state file.
  - `launch::LivenessTiming` (`Default` is the old 20 s / 15 min / 1 s) and `launch::wait_for_liveness` (the previous session is optional).
  - `stop::stop_lane` (`lane-stop`: the verified kill, the settle wait, the clock margin) and `launch::launch_and_wait` (`lane-start`: spawn and wait, no kill); `relaunch::kill_and_relaunch` is `kill_and_relaunch_with`: checks, `stop_lane`, spawn, `wait_for_liveness`. The old entry points (`claude_argv`, `spawn_relaunch`, `wait_for_relaunch_liveness`, `kill_and_relaunch`) remain, delegating, with their tests unedited.
- Fix: the clock margin was subtracted in signed arithmetic, so a clock within five seconds of the epoch produced a start-time bound near `u64::MAX`; it is now `stop::launched_after`.

## 0.10.1

- lane-restart: `mod relaunch` moves out of the binary into the library as `pub mod relaunch` (PR #132), with its tests, so agentlife can use it instead of copying it. A pure move: the text is unchanged apart from layout and crate paths. Newly `pub`: `claude_argv`, `extra_launch_args`, `has_dev_channels_flag`, `first_unsafe_argument`, `strip_session_identity_env`, `host_wrapped_argv`, `spawn_relaunch`, `wait_for_relaunch_liveness`; `lane_restart::state_dir()` is the fixed state directory the binary already used. No behaviour change to `lane-restart.exe`.

## 0.10.0

- user-request: a new request kind, `RestorePlan` (agentlife; board 150, CireSnave 2026-10-08, verbatim: "One-shot."). It is a ONE-USE approval: no duration, never forever, spent by `Store::spend_one_use` before the restore runs (a second use is refused; a crash mid-run needs a fresh approval). It binds exactly one frozen plan: the subject is `restore_plan_subject(hash)` and the pending request's `bound_hash` must be that hash, so a changed plan voids it without asking. Restored-after-restart requests re-prompt and Cancel closes (as #4). The Hello prompt shows who, what (the plan) and `one use`. One plan, one use: while an approval for a plan is unspent no second request or approval for it is accepted. A plan hash is lowercase only (the store compares subjects case-folded). It does not cover other plans, wider permission modes, stop/park or later wakes. `user-request list` shows an unspent one-use approval as `ONE USE, not yet spent`, never as FOREVER.
- Install `user-request`, `with-secret` and `lane-restart` together from this release: a binary built before `RestorePlan` cannot read a store that holds one, so it sets that grants file aside and treats the store as untrusted (the existing newer-schema rule: revoking still works, nothing is overwritten).
- Store files are now flushed to disk before the rename that publishes them (`write_atomic`), so a spent one-use approval survives a power loss.
- **Breaking:** `Grant` gained `OneUse` and `MaxGrant` gained `OneUse`, so an exhaustive `match` on either must handle it; `KindId::ALL` is now `[KindId; 3]`; `Grant::OneUse` is within no existing kind's maximum, and `Grant::within` for a `RestorePlan` accepts nothing but `OneUse`. Nothing outside this workspace matches on them.

## 0.9.1

- New crate `lane-state` (spec 5.4 step 1, PR #130): `facts`, `state`, `paths` and the pure claude-process items `lane_state_writer` shared with agentlife (`claude_proc`, including `SESSION_IDENTITY_ENV_VARS`), moved out of `lane-restart` with their tests. A pure move: `lane-restart` re-exports the old paths, and `with-secret` now depends on `lane-state` instead of `lane-restart`. Visibility widened: `ModelField::into_string`, `transcript_project_dir`, `facts::exe_matches`, `SESSION_IDENTITY_ENV_VARS`. Not published.
- This bump also covers the docs-only and test-only PRs that rode it: #128 (the approved architecture spec) and #129 (the Python import-direction test).

## 0.9.0

- user-request #5: a `LaneDialogBypass` grant is for ONE lane's ONE dialog (PM ruling 2026-10-08, per-lane only). The subject is `lane_dialog_subject(lane, dialog)`, shown whole in the Hello prompt; a grant for lane X never answers lane Y's dialog.
- **Breaking:** a `LaneDialogBypass` request, approval or pending request whose subject is not that shape (the old bare handler id) is refused (`Request::check_subject`, `Store::add`, `Store::submit`), and `Store::find` never matches one. Nothing outside this workspace's tests used the kind yet.

## 0.8.0

- user-request: durable pending requests (`submit`, `begin_answer`, `withdraw`, `bound_hash`; PR #125).
- **Breaking:** `store::Attempt` gained the public field `pending: Option<String>`, so code that builds an `Attempt` by struct literal must set it (nothing in this workspace does).
