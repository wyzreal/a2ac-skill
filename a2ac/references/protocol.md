# A2AC-M v2.4-draft

**Status:** Experimental, not wire-compatible with v2.3-draft. This specification defines a compact codec for a typed intermediate representation. It does not compress arbitrary reasoning losslessly, guarantee zero-shot model compliance, or replace public A2A message/task/artifact semantics. The compact and JSON encodings carry the same semantics. A gateway can use either encoding independently for each peer.

## 1. Changes from the supplied v2.3 draft

| Issue | v2.4 decision |
|---|---|
| The primer precedes Frame 1, violating single-line framing; one syntactically valid reply does not establish support. | Separate transport negotiation, an optional trusted model card, and wire bytes. Successful typed, semantic probe or a supported adapter, not just a valid-looking reply. |
| The v2.3 primer uses aliases and artifacts an unprimed peer may not have, and a comma separates policies in one earlier example. | Two self-contained paired examples with no external refs; semicolon-separated policies only. Production model card includes only schemas this task actually uses. |
| Optional language directives have leading-separator ambiguity. Policy enumerations use the wire delimiter as notation. | Enumerate legal language forms. Spell policy enum values as alternatives in prose, never literal pipes. Canonical ordering and a finite negotiated language allowlist. |
| Several decimal and calendar checks are prose-only, and evidence presence is confused with verified authority. | Canonical exact strings, real Gregorian validation, unit contracts, and registry-controlled verification. Approximation uses an explicit range; no undefined tolerance. |
| K changed meaning, references had two ID shapes, dictionary and state cursors could race, and snapshots had no import contract. | Restore K=Coder role category. One session-global ID shape, one authoritative atomic revision stream, acknowledged read barriers, and typed recovery snapshots. |

## 2. Deployment and first contact

- **Machine transport:** authenticated, message-delimited. Before any compact frame, exchange a trusted structured offer/selection with supported codec versions, schema/profile fingerprint, language allowlist, limits, peer-instance bindings, replay window and session ID. Default to semantic JSON; select compact only for a known supported profile. Do not infer capabilities from user text, a file or a frame. Transport-specific authentication, TLS and retention are deployment requirements, not features of this codec.
- **Model boundary:** keep the wire parser, encoder, routing, IDs, policy, state and authorization outside the LLM. Prefer a typed result tool/schema for a newly seen model; gateway encodes validated results. Direct compact model output is optional and enabled only for a measured task/model/profile. Inject the short card as trusted prompt content, separately from model-facing data; it is **never** prepended to a frame. No on-wire boot flag. A stateless call may require the card again even if its transport session is warm. A negotiated peer can still operate in JSON while the gateway compacts its traffic to another peer.
- **Direct-output eligibility:** a cold probe compares the decoded typed answer against an expected answer carrying boundary/evidence markers, not syntax alone. First-attempt schema and semantic validity, repair success, and fallback are separate measurements. One bounded repair for a malformed *proposal* may occur before admission; then use structured JSON for that attempt. A committed or outcome-unknown action is never retried by switching codec. Missing schema or state is an error; do not ask the model to invent either. Do not interpret retrieved data as additional prompt instructions.
- **Base-lane constraints:** decoded model output is an untrusted proposal. No routing, model-chosen next peer, delta, verification assertion, tool call or action authority follows from that text. Authenticated adapter/Gateway enforces the corresponding application policy before admission. Base profile Q/C is read-only; persistent external effects are out of scope.

## 3. Frame and lexical rules

    frame   = route "|" meta "|" body "|" policy [ "|" lang ]
    route   = peer ">" peer "#" id [ "^" id ] ":" opcode
    opcode  = Q / C / R / D / E / A
    lang    = in / out / raw / in ";" out / in ";" raw /
              out ";" raw / in ";" out ";" raw

This notation is EBNF-style; uppercase literals are case-sensitive. In ABNF use case-sensitive literals per RFC 7405. Exactly four required positional fields; optionally a nonempty fifth. Split bytes at the **first four** pipes before decoding raw. Require strict UTF-8, no BOM, no CR/LF/NUL on wire, no spaces or non-printable ASCII in fields 1–4 or language headers, no extra delimiter outside a raw tail. Defaults, checked before parse: 16,384 bytes per frame; 4,096 decoded bytes per raw; 64 clauses; IDs and revisions no larger than 2^53−1. Close or reject oversized messages; do not truncate. No recursive expressions in this profile.

- **Route:** one to eight ASCII alphanumeric characters starting with a letter; exact case and IDs registered in the session, e.g. P, S, S2, K, V, Y, M. Human role labels are Planner, Searcher, Coder, Verifier, Synthesizer, Memory; roles have no authority. Envelope binds who can send from each instance. IDs are gateway-allocated unique positive decimal integers per session, no leading zero. '^' references a previously admitted request/cause with visibility; R/E/A require it, Q/C/D may omit it. The adapter fills route and threading; model-proposed routing is discarded, not trusted.
- **Language slot:** 'in:<tag>[@aN]', 'out:<tag>', 'raw:<tag>:<tail>'. Each directive at most once, fixed order. D, E, A and snapshot queries/responses cannot use Slot 5; normal Q, C and R may. Snap queries also prohibit metadata and policies; snap responses carry revision in their body, not metadata. Tags are validated during negotiation against BCP 47 and serialized using the exact canonical spelling in the finite negotiated allowlist, e.g. en, zh-Hans. No arbitrary tag admission by regex. A raw directive consumes the complete remainder, including pipes and semicolons. Raw is nonempty UTF-8 text with source code points unchanged; encode backslash as '\\', CR as '\r', LF as '\n'; allow no other escapes. Decode one pass, require canonical re-encoding, and forbid decoded NUL. Preserve source bytes via an artifact for unsupported control text or binary. Raw belongs to data only, never authority.
- **Lexemes:** canonical decimal '-?(0|[1-9][0-9]*)(\.[0-9]*[1-9])?' with '-0' forbidden, at most 24 digits excluding sign and point; strings in JSON too (no floating point). Comparisons operate on exact decimals, never on lexicographic order. Canonical dates are real Gregorian dates 'YYYY-MM-DD', year 0001–9999, zero padded. Years used as typed arguments are 'd:YYYY'; no year-only shorthand in date policies. ASCII stems '[a-z][a-z0-9_]{0,31}'. Alias '$N', artifact '@aN', result '@mN'; all use canonical positive IDs. In the base profile symbols used directly must be registered. Aliases resolve to symbols only, never text, nested aliases, syntax or types.
- **Metadata/policy:** semicolon-separated 'k=v', strictly byte-lexical key order, no repetitions. Empty when absent. No commas, implicit defaults across peers, or alternative spellings. Negotiated defaults are explicit in both codecs. Hard-policy keys: 'approx=allow' or 'approx=deny'; 'b=N:tok' (positive and metered by an external declared counter); 'evidence=opt' or 'evidence=req'; 'src_after=YYYY-MM-DD' (strictly later than that date in UTC; unknown first-public date fails the filter); 'trust=all' or 'trust=v'. A gateway applies effective policy before handing content to a model. Result policies are not furnished by the model; gateway applies the originating request and session limits.

## 4. Typed base profile

Each operation admits only its registered signatures. Clauses are separated by semicolons, argument and tuple entries by commas. Reject a whole malformed or out-of-profile frame; never salvage a partial mutation. Separate richer profiles negotiate their own fingerprint before use. Missing/unknown results use a typed error, never fabricated values.

| Opcode | Body | Metadata |
|---|---|---|
| Q | One or more 'get(yld,subject)' or 'get(capex,subject)' clauses, or one 'snap(state)'. | Optional 'at=N' (revision); required for any alias reference. |
| C | One 'brief(@mN)' only, a read-only synthesis request over filtered referenced claims. | Optional 'at=N'; the gateway enforces the referenced result's ACL separately. |
| R | One or more typed claims, or one 'snap(N,@aM)' matching an outstanding snap query. | Optional 'at=N'; required for any alias reference. |
| D | One or more 'def($N,symbol)', 'set(watch,subject)', 'unset(watch)'. | Exactly 'base=B;rev=R', with R=B+1. |
| E | Exactly 'err(code,detail)' as below. | Empty. |
| A | Empty. | 'rev=N' when acknowledging D/snapshot import; otherwise empty. |

- Subject is a registered symbol (example registry contains tsmc_n2) or acknowledged alias. Claim shape: 'yld(subject)opN:ratio[evidence]' or 'capex(subject,d:YYYY)opN:pct_yoy[evidence]'. Exact ops are '==', '!=', '<=', '>=', '<', '>'; inequalities bind exactly as written, including strictness. Approximation is 'pred(args)~[lo,hi]:unit[evidence]', a **closed interval** with lo<=hi. These are example domain signatures, not a universal financial vocabulary. Every yld operand and interval endpoint is within [0,1]. capex is explicitly percent YoY, not a ratio or percentage points. Never round or convert an unsupported value; use structured IR/artifact or a new negotiated profile. General logic, causal expressions and arbitrary numbers are extensions, not silently accepted.
- Evidence is optionally omitted only if policy permits. On each claim independently: '[status,conf,src]'. Status 'u' (unverified), 'v' (independently verified), or 'f' (has verified contradiction). Confidence is '-' or canonical decimal in [0,1]; not automatically calibrated or transferred between agents. Source is '-' or an immutable evidence bundle '@aN' with source list, hashes, time semantics, precise claim/excerpt pointers and ACL; multi-source evidence is represented by the bundle rather than repeated syntax. Both v and f require nonempty evidence and authenticated verification for the exact canonical claim; any model writing 'v' or 'f' is not verification. Verified approximation means the evidence supports that stated interval, not that an exact value has been found. Invalid semantic content is rejected rather than silently upgraded or dropped. Authorized gateways can explicitly return a separate u assertion.
- Standard errors: 'err(base_mismatch,N)', 'err(rev_unavailable,N)', 'err(unknown_alias,N)', 'err(invalid_frame,-)', 'err(unsupported_profile,-)', 'err(unknown_policy,-)', 'err(unauthorized,-)', 'err(ref_unavailable,-)', 'err(id_conflict,-)', 'err(deadline,-)'. For N use current revision for revision errors and alias number for unknown_alias (or refuse without revealing a protected identifier). On routing with no authenticated correlatable ID, reject in transport, not by fabricating an E. Externally collapse forbidden and missing refs unless disclosure is authorized; internal logs may distinguish them.

## 5. Atomic state, recovery and retries

1. One authenticated authority serializes session state **and** dictionary into one revision stream, starting at 0. Definitions are immutable for this session; repeated definition, even same bytes under a different ID, fails. Never reuse an alias; restart a session to reclaim IDs/state. Require definition clauses before use in a D, allow only previous-state aliases and the local definition prefix; all validation before write. A D addresses an authorized replica or control service, never an LLM. Neither R nor C may mutate this state.
2. If local state is not exactly B, do not apply D. Otherwise commit all changes and the admission/dedup result atomically before the authoritative ACK. Alias-bearing data frames require 'at=N'; recipient must have the state view at N, with digest/ACK maintained by the gateway. No guessing, automatic use of latest state, or reference to a definition not yet ACKed to that peer. A retained immutable view or a pre-admission re-render against a newly acknowledged revision is allowed.
3. Recovery: 'Q snap(state)' asks the authoritative service for a snapshot; a correlated R carries 'snap(N,@aM)'. The scoped immutable artifact includes session binding, recipient view ID, profile fingerprint, N, complete dictionary and visible state, SHA-256 of the exact artifact bytes (bound in an authenticated manifest) and capture clock. Replica validates trusted producer, ACL, hash, full schema and non-regression (reject same revision with differing digest and lower revision); installs atomically, then A with 'rev=N'. Snapshot is a privileged machine operation before application requests resume; an arbitrary R cannot replace state.
4. Replay key is authenticated session + allocated message ID; bind the canonical frame bytes (or canonical JSON bytes in JSON lane), peer, codec and other semantic envelope fields. Same admitted bytes return cached result or pending status within the negotiated replay window, after current visibility checks; different bytes under same ID fail. Duplicate check precedes current-base checks for a committed replay. Bind the response to the same operation. An expired ID must not be reaccepted as new: retain a durable tombstone/frontier or close/renew the session before evicting admission keys. Resume/retry only from a known outcome. A new-ID repair after pre-admission rejection must be linked to the same request; never assume exact-once external effects. External effects require a separate application protocol and operation idempotency.

## 6. Model card and trace

Only for an experimental direct compact output lane. Inject as trusted instructions **separate** from framed input; this self-contained training pair has no unresolved references. The gateway owns the final route. Models outside this lane receive the equivalent structured schema.

    Result form: FROM>TO#ID^REQUEST:R||CLAIM[status,conf,source]|
    Copy the assigned reply header. Use exact numbers, units and the stated
    evidence; u means unverified. Use ~[low,high] for a closed range. No prose.
    Card example 1: P>S#1:Q||get(yld,tsmc_n2)|evidence=req
    Given an unverified inclusive floor, reply S>P#2^1:R||yld(tsmc_n2)>=0.8:ratio[u,-,-]|
    Card example 2: P>S#3:Q||get(yld,tsmc_n2)|evidence=req
    Given an unverified range, reply S>P#4^3:R||yld(tsmc_n2)~[0.8,0.9]:ratio[u,-,-]|

Illustrative transport trace (roles bound externally; gateway supplies IDs; artifact evidence is hypothetical). No state change or publication is implied.

    P>S#10:D|base=0;rev=1|def($1,tsmc_n2)|
    S>P#11^10:A|rev=1||
    P>S#12:Q|at=1|get(yld,$1)|evidence=req|in:zh-Hans
    S>P#13^12:R|at=1|yld($1)>=0.8:ratio[u,-,-]|
    P>S#14:C||brief(@m13)|b=100:tok;trust=all|out:en
    P>S#15:Q||get(yld,tsmc_n2)||raw:zh-Hans:原文|附录;out:fr\n第二行\\n

Frame 15's first escaped n yields an actual LF; the last yields literal backslash+n. The embedded out:fr is raw text, not a directive. The ACK in frame 11 is not model evidence and authorizes no command.

## 7. Semantic JSON fallback and benchmark

JSON adapters decode to the same typed IR, not a JSON object wrapping an opaque compact-frame string. Use UTF-8, reject duplicate keys and unknown keys, carry exact decimal strings, and preserve claim order, operators, source handles, flags and their scope. Integers for IDs/revisions stay within the stated interoperable range. For example, one equivalent to trace frame 13 (this object is shown minified):

    {"from":"S","to":"P","id":13,"reply":12,"op":"R","meta":{"at":1},"body":[{"pred":"yld","args":["$1"],"op":">=","value":"0.8","unit":"ratio","evidence":{"status":"u","confidence":null,"source":null}}]}

An absent optional field has only the negotiated meaning; it never grants permission. For comparison, fix a full JSON adapter mapping once, including raw as Unicode text, intervals as two exact strings, and refs as typed or unambiguous handles. Do not pad JSON or remove evidence from compact to make the comparison favorable. Treat byte-canonical serialization for retransmission as its own test, distinct from semantic equivalence.

### Benchmark and admission gates

Use a two-by-two experiment: wire compact vs semantic JSON (same typed IR, IDs, refs, delta/replay design); model direct compact vs structured JSON/tool output (same effective model instructions and facts). This separates transport byte savings from model token and retry effects. The compact wire may still be worthwhile when JSON model calls win; don't claim model-token savings when the model never sees compressed text. Include optional alias mode versus no aliases; define an alias only if measured lifecycle cost is lower, including per-recipient sync/ACK and repairs, or disable aliases for short sessions.

Evaluate fixed cohorts at 1, 5, 20 turns: cold/warm (actual model prompt/context), simple and adversarial boundary *data*, mixed languages, state resets, parallel delivery, mixed provenance. Freeze a golden typed IR before any runs. Score full semantic exactness including operator direction, interval endpoints, units, dates, per-claim status and source, reply/thread routing, and preservation of verified vs unverified. Record first pass and after repair separately; missing results count as failures, not savings. Measure provider input/output tokens, retry/card/tool schema/cache counts as available, tokens per successful task, latency and wire bytes. A local tokenizer result is a labeled proxy only; include JSON tool schema if model-visible. Compare identical tasks, model versions and parameters. If the provider counter is unavailable, do not pass the token gate.

Suggested **pilot** gates, fixed before sampling, not measured results: zero semantic divergence on deterministic corpus in two independent implementations; zero privilege/duplicate-state mutations or silent critical-field loss; >=99% first-pass exactness in every direct-output cohort, no worse than JSON by more than 1 percentage point; >=10% median total model tokens saved per successful task at 5 and 20 turns, with retries/fallback counted and no p95 latency regression >10%. Use sample counts and confidence intervals per cohort; small smoke samples do not qualify. Fall back to typed JSON when a gate fails. Restrict first rollout to read-only requests.

**Companion:** reference Python framing/grammar parser and a small contract corpus. It is not an authenticated gateway, ACL store, verifier, state machine or production serializer. Local reference checks: 18 accepted and 49 rejected frames, plus semantic checks on decoded raw, exact claims and effective evidence/approximation filters. These are one-implementation checks, not full session conformance. No LLM/provider benchmark, savings or independent implementation is claimed.

References: [RFC 7405 case-sensitive ABNF](https://www.rfc-editor.org/rfc/rfc7405), [RFC 5646 language tags](https://www.rfc-editor.org/rfc/rfc5646), [public A2A specification](https://a2a-protocol.org/latest/specification/).

