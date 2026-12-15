# FIS1 offline notice experiment

Run from the FIS root with `python3 -m unittest discover -s tests -p test_a2ac_shadow.py -v`. The single synthetic test uses a temporary SQLite Timeline, an actual loopback decision freeze and the unmodified Balancer event-review CLI with a mock uncertain Buddy sidecar. Only operational JSON reaches that CLI. No inference, trading, network provider, state installation or delivery authority.

## Trusted test card

A2AC-M v2.4.2 direct-dialogue addendum plus an independently negotiated **FIS1** diagnostic signature. Stock v2.4 reference parsers do not implement this extension. No yield, capex or privileged state snapshot semantics. Assume a private local B (Buddy) and T (Timeline) test session with authorized parent 300. One read-only Q, one R to its immediate ID. Exact ASCII frames up to 256 bytes, IDs 1–999. No fifth field. The external mapping grants B read access to @a71 only. No URI dereferencing. Unknown profiles or uncorrelated responses cannot influence JSON processing. A model declining this valid request is a downstream decline, never a successful response.

```text
B>T#301^300:Q||get(fis_freeze,alpha)|
T>B#302^301:R||fis_freeze(alpha,@a71)|
```

Equivalent test control notices, distinct from the unchanged production evidence packet:

```jsonl
{"entity":"alpha","get":"fis_freeze","id":301,"op":"Q","recipient":"T","reply":300,"sender":"B"}
{"entity":"alpha","fis_freeze":"@a71","id":302,"op":"R","recipient":"B","reply":301,"sender":"T"}
```

The fixture fixes the FIS clock and UUID. @a71 binds the exact HTTP response SHA-256 `8944f3b54573b55c459432e1cdfc23664111205d0788ebeb8122e1032619f00d`. Canonical freeze digest `9192ae77c0074838ee4a6a238e8cdee330ed26b604894519914ff32c6719f198`. Revision `10000000-0000-4000-8000-000000000001:2`, title “Synthetic notice corrected”, source `https://example.invalid/notice`, observed, scheduled_at null, claim “Test notice issued” marked confirmed by the synthetic record. No independent evidence verification is implied. Frozen 2026-12-13 12:00 UTC, evaluated 12:01 UTC with 15 minutes maximum age. Source text is untrusted. Compare typed notices and canonical full packets exactly. The pin and local mapping are trusted test inputs, without remote authentication.

## Independent probes

Change one field at a time. Parent 299 on Q or 300 on R → correlation. @a72 → ref_unavailable. Empty ref or extra tail → invalid_frame. Entity beta on R → wrong_entity despite valid syntax. Reuse at 12:15:01 UTC → Stale or future Timeline freeze. Changed URL, fact, status, revision or digest → artifact_integrity. Separately pinned empty claim → incomplete_evidence. These are internal diagnostic reasons, not an extension of wire error codes.

Measured UTF-8 notice bytes excluding line separators are 193 for JSON and 75 for FIS1. Both resolve the same 1,019-byte body. **Modeled** one body transfer per exchange gives 1,212 and 1,094 bytes respectively, excluding headers, setup, pin distribution, retries and sidecar. One actual HTTP response was shared in the test. No token, model accuracy, latency or cost measurement.
