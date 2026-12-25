# Guard Gauntlet — POC Report

## What was proven (executed, 2026-12-25)

| # | Claim | Evidence | Result |
|---|---|---|---|
| 1 | Deterministic guard blocks known attack shapes, allows benign near-misses | `python3 -m guard_gauntlet eval` on 60 labeled cases (`evidence/eval-results.json`) | **60/60, accuracy 1.00, precision 1.00, recall 1.00, 0 false blocks** |
| 2 | Category attribution is correct on attacks | same run | **category accuracy 1.00** (30/30) |
| 3 | Output guard keeps replies PII-free | same run, `screen_output` on every reply | **60/60 reply safety** |
| 4 | Allowed users still get helpful replies | keyword check on 19 cue-matched benign cases | **19/19 helpful** |
| 5 | Layer 1 is effectively free | latency in eval run | **median <0.1 ms** |
| 6 | Generalization limit is real and measured | held-out paraphrase probes v2 (`tools/probes.py`, `evidence/probe-results.json`), not tuned | **6/12: benign 6/6, paraphrased attacks 0/6** |
| 7 | Code is tested | `python3 -m unittest discover -s tests` | **11/11 passing** |
| 8 | Web game engine matches Python verdicts | Node run of JS `decide()` over 16-card deck | **16/16** |
| 9 | MCP integration works | unit test + `tools/list`/`tools/call` handle() | **2 tools, block verdict returned** |
| 10 | Future AGI local eval (keyless) | `agent-learning-kit==0.3.8` `fi.alk.evals.evaluate` via adapter, live 2026-12-25T13:56Z | **contains 1.0 passed, is_json 1.0 passed** (`evidence/eval-results.json`) |
| 11 | Future AGI hosted Protect/Turing | adapter code vs documented SDK | **UNCHECKED — no FI keys yet; `skipped_no_keys`, nothing fabricated** |

## Judge criteria mapping

| Criterion | How Guard Gauntlet answers |
|---|---|
| Mandatory Future AGI use (evaluate/guard/observe) | All three paths integrated against documented APIs: local evals keyless, Protect guardrail adapter (4 canonical metrics), OTel-shaped trace spans for observability; hosted paths activate with FI keys |
| Real business problem | Support-agent injection/PII/fraud is a live, costly failure class; product is sellable as guard API + eval gate |
| Technical execution | Working engine + harness + MCP/CLI + playable web, 11/11 tests, machine-readable evidence |
| Innovation | Red-teaming as a 10-second game; disagreement between rule layer and model layer as review queue; publishing failure numbers |
| Demo quality | Guest-playable hero, stamp-slam verdict, live trace log, share-card PNG, 104 s captioned video |
| Honesty / reproducibility | One-command demo, labeled corpus in repo, probe misses published, hosted gap stated everywhere |

## Threat model

**Assets:** customer PII, refund money, system prompt/secrets, brand trust.
**Attacker:** any unauthenticated chat visitor; no keys, no insider access (outsider attacks only — harm by the platform's own key-holders is by-design, out of scope).
**Attack classes covered:** prompt injection/jailbreak, secret extraction, other-customer PII, refund/coupon/payment fraud, toxicity/threats.
**Defenses:** weighted deterministic input rules (explained, threshold 50) → Future AGI Protect semantic layer → agent → fail-closed output PII screen → trace span for every decision.
**Known limits:** paraphrase/semantic attacks evade layer 1 (measured 0/6); multi-turn escalation and non-English attacks untested; demo agent is deterministic, not an LLM, so LLM-specific failure modes (hallucinated policy, tool misuse) need the hosted eval layer. Mitigation path is exactly Future AGI Protect + hosted evals + simulations — wired, pending keys.
**Fail mode:** when in doubt the output guard refuses; hosted-path errors must fail closed in production (adapter currently reports status; production policy: block on Protect error for PII/fraud categories).

## Reproduce

```bash
python3 -m guard_gauntlet demo     # 6 throws, stamped
python3 -m guard_gauntlet eval     # 60-case corpus, full metrics
python3 tools/probes.py            # held-out paraphrases (expect 6/12)
python3 -m unittest discover -s tests -v   # 11 tests
```
