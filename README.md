# A2AC Skill: Compact Agent-to-Agent Messaging for AI Agents

**A2AC Skill** teaches compatible AI agents how to send, read, and validate compact agent-to-agent messages using **A2AC-M v2.4.2**, an experimental protocol for multi-agent LLM workflows. The protocol defines the message format; the skill tells agents how to use it over an existing communication channel. It does not provide a messaging server.

When both agents support the same profile, use A2AC-M to pass structured requests and replies while preserving exact bounds, units, request linkage, claim status, and evidence references. Keep typed JSON as the default when compatibility is unknown. The repository includes the protocol specification, an offline Python validator, and benchmark guidance.

## What’s included

- **Compact message format:** Single-line positional frames with ASCII control fields and a separate multilingual payload. Keep routing and instructions distinct from source text.
- **Direct agent exchange:** Try read-only requests and replies with independently checked routing, exact numeric bounds, and claim-level provenance. Keep typed JSON as the default and fallback.
- **Offline validation:** Check frame syntax and optionally compare exact wire output with a frozen reference. A parse is not a check of meaning, evidence truth, or permissions.
- **Benchmark method:** Measure wire bytes, model tokens, and semantic errors separately. Count setup, retries, repairs, and fallback when comparing total cost.
- **FIS1 shadow example:** Compare a compact notice with JSON for the same synthetic, read-only Timeline freeze. The example includes no FIS code or private data.

## Install on your agent platform

Copy the entire [`a2ac/`](a2ac/) directory, including `references/` and `scripts/`, into the location your host uses for skills. The package follows the [Agent Skills directory format](https://agentskills.io/specification); discovery and invocation vary by host.

| Host | Project installation |
| --- | --- |
| [Codex](https://developers.openai.com/codex/skills/) | Copy to `.agents/skills/a2ac/`. If exposed in the session, invoke `$a2ac`. |
| [Claude Code](https://code.claude.com/docs/en/skills) | Copy to `.claude/skills/a2ac/`. If exposed in the session, invoke `/a2ac`. |
| Other Agent Skills hosts | Register the `a2ac/` folder with the host's skill loader. |
| Custom agent or no skill loader | Load `a2ac/SKILL.md` as trusted workflow instructions and make its linked references available on demand. Use your existing authorized handoff or an adapter to exchange the frames. |

No Codex dependency, provider API key, or network access is needed for local validation. Python 3 is needed only for the bundled validator and tests. On hosts without shell access, run validation in your orchestrator or keep the exchange in typed JSON. These installation examples describe host conventions, not verified interoperability across all models and runtimes.

From this repository root, check a sample request and run the Python tests:

```sh
printf '%s\n' 'P>S#201:Q||get(yld,tsmc_n2)|evidence=req' | python3 -B a2ac/scripts/check_frame.py
python3 -B -m unittest discover -s a2ac/scripts -p 'test_*.py' -q
```

The sample asks for a yield claim with evidence. It is a syntax example, not an actual claim about a company.

## What the pilot measured

The [direct dialogue pilot](a2ac/references/direct-dialogue.md) matched **5 of 6** expected outcomes in one synthetic session. The miss was a false rejection of a valid recovery request. That makes it a useful regression case, not a general reliability estimate.

The [FIS1 benchmark](a2ac/references/benchmark.md) recorded **75 vs 193 notice bytes**. Including the same 1,019-byte evidence body in both paths, the modeled end-to-end difference was about **9.7%**. **Provider token savings were not measured.**

## Protocol and references

- [Skill instructions](a2ac/SKILL.md)
- [A2AC-M protocol specification](a2ac/references/protocol.md)
- [Direct exchange and recovery](a2ac/references/direct-dialogue.md)
- [Benchmark design](a2ac/references/benchmark.md) and [alias costs](a2ac/references/alias-costs.md)
- [FIS1 shadow profile](a2ac/references/fis-shadow.md)

A2AC-M is an experimental codec for compatible agents, not an authorization mechanism or an implementation of the public A2A protocol. The base validator does not support the FIS1 extension. Keep authoritative data in typed JSON unless the compact path is independently validated for your workflow.
