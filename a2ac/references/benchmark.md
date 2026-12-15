# Benchmark A2AC without moving the goalposts

Compare alternatives using the same typed facts, evidence, authority and transport conditions. A useful model-side experiment includes direct compact prompts, structured JSON prompts, and a tool/schema-to-gateway lane where the model never sees the compact transport. A useful wire experiment includes named and short-key typed JSON under the same batching and compression. Include serialized headers, alias installation, ACKs, recovery, repair and fallback where observed. A short alias only pays if its full measured lifecycle is cheaper; ties stay literal. See [alias and deployment addendum](alias-costs.md).

Record actual provider input/output and caching when available, total tokens per successful task including failed attempts, exact semantics/critical field errors, covered vs untested cases, first-pass and after-fallback success, and latency. Model-token savings are not implied by adapter bytes. Use held-out cases, small bounded pilot rounds, and preserve the JSON default until independent conformance and the declared performance gates pass. A successful local parser run is not a model experiment.

FIS1 prior pilot: 75 vs 193 notice bytes; the shared evidence body was 1,019 bytes. Counting that body once per lane gives a modeled end-to-end reduction of about 9.7%, not 61.1% and not tokens. The original experiment used a synthetic case and one HTTP evidence response; do not generalize it to deployed transport.

