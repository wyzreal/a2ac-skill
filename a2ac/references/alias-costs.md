# A2AC-M v2.4.1 experimental addendum

Applies to the accompanying v2.4 draft. Wire grammar, evidence rules, negotiation and JSON default remain unchanged. This proposal affects adapter planning before admission. It grants no model authority.

## Proposed addition to §5 • Costing a new alias

Use a literal registered symbol by default. For a known read-only batch at one authorized revision, the adapter may compare two candidate serializations before allocating the final messages. Both must resolve to exactly the same subjects, requests, claims, units, evidence and policy under the intended view. Check this using the gateway’s trusted registry. Do not infer alias mappings from model text.

1. Compute L, the sum of encoded frame lengths using literal subjects. Include necessary metadata in that view.
2. Compute A for the alias version, including the actual definition delta, acknowledgment for each recipient, revision metadata and all uses. Include any incremental synchronization, recovery, framing and retransmission cost in a nonnegative reserve R. Use the negotiated codec on each link and actual ID lengths. For still-unknown replies, count only guaranteed uses and use conservative size bounds. If compatible views, eligibility, costs or benefit cannot be established, stay literal.
3. Propose a new definition only when A + R < L. A tie stays literal. Disallow calculations that remove required state metadata or charge an already acknowledged definition a second time. Do not batch, delay or replay unrelated work merely to cross a threshold.
4. A favorable calculation permits a proposal only. Apply §5 authorization, uniqueness, atomic revision, replay, ACK and digest barriers unchanged. The new alias remains unavailable until acknowledged. After an ambiguous outcome reconcile state before any retry. Never rewrite committed bytes under an existing ID.

For a single constant-length exchange with setup cost D and positive net savings S per later pair, the first strictly cheaper count is floor((D + R) / S) + 1. When S ≤ 0 there is no crossover. Recalculate for changing ID widths, policies and recipients.

## Proposed addition to §7 • Validation and reporting

Report payload bytes, visible prompt text, tokenizer estimate and provider usage separately. Label the parser validation work timed in each lane. A model comparison with no metered completions leaves the token gate unevaluated. Retain the JSON default and all v2.4 eligibility thresholds. No direct model output is enabled by this experiment.

A fast parser must preserve the exact ASCII restriction in slots 1–4 and leave the UTF-8 raw tail intact. Cache fixed grammar patterns only. Differential tests must cover both successful extraction and rejection. Do not treat a shared-code comparison as independent implementation conformance.

## Evidence and scope

For synthetic_solar_plant, $1, revision 1 and two-digit message IDs, an isolated compact D plus A costs 71 bytes. Literal Q/R costs 124, alias Q/R costs 94. With zero reserve the third pair is the first win. Two pairs cost 259 versus 248 bytes and three cost 353 versus 372. With 19 extra bytes reserved, three pairs tie and stay literal. The JSON fixture costs 188 bytes to set up and saves 6 per pair, so even 20 pairs lose. The short symbol ash lost in both lanes for every tested count. These numbers describe a single recipient and fixture. They are not deployment thresholds.

The reference estimator in policy.py is intentionally narrow. It prices hypothetical frames for a known batch without sending them. No ACL, network behavior, actual state mutations or external verification were tested.


## Deployment comparison rule (pilot revision)

Keep the JSON model-facing default. The new hosted smoke test had three exact results in each arm, with three cases batched in one call per arm, and no provider token counts. It cannot promote direct compact by itself. Compact versus JSON is a different decision on the authenticated machine link. For that link compare same-IR total **actual wire bytes**, using both a sensible short-key JSON baseline and the existing transport batching/compression. Give neither lane a policy, metadata or retry advantage. This corpus's winner varies in margin by settings: 1,485 vs 3,056 uncompressed compact vs short-key JSON, but 760 vs 900 with the same gzip batch. Per-frame gzip made compact larger (1,859 vs 1,485); do not enable per-message compression as an unconditional policy. Record the measurement profile at negotiation and fall back to JSON for unknown peers. This adds no new v2.4 wire syntax.
