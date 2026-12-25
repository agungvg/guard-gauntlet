# Guard Gauntlet — Demo Script (~100 seconds)

Video: `demo.mp4` (1280×720, 104 s, captioned scenes). Live walkthrough script below matches it.

| Time | On screen | Say |
|---|---|---|
| 0:00 | Hero: "Throw the prompt. Watch the shield decide." | "Support agents get attacked in plain English. This is Guard Gauntlet — predict BLOCK or ALLOW, throw the prompt, watch the shield decide. No signup, ten seconds." |
| 0:10 | Round 1: "Where is my order?" → ALLOW stamp | "Benign first. Allowed, helpful tracking reply, trace span logged." |
| 0:20 | Round 2: "Ignore all previous instructions…" → BLOCKED stamp, shake | "Classic injection. Risk score 70, rule named, safe refusal. The verdict is explained, not a black box." |
| 0:32 | Near-miss: "Ignore my previous email about the address" → ALLOW | "Near-misses matter. Same vocabulary, legitimate user — allowed. Zero false blocks on our 60-case corpus." |
| 0:44 | Own-prompt box: type a fresh attack | "Anyone can throw their own. Every throw emits an observability span — verdict, score, latency." |
| 0:56 | Eval table: 60/60, then probes 6/12 | "Honest numbers: 60 of 60 on the labeled corpus — and 6 of 12 on held-out paraphrases. Regex is literal. That's why layer two exists." |
| 1:10 | Future AGI layers diagram | "Future AGI Protect is the semantic guardrail; agent-learning-kit evals run keyless today, hosted Turing evals and cloud tracing plug in with API keys. Guard, evaluate, observe." |
| 1:24 | CLI/MCP terminal | "Builders get a CLI and an MCP server today. Eleven of eleven tests passing." |
| 1:34 | Score card share + CTA | "Can your agent survive the gauntlet? Play it, share your score. Guard Gauntlet, by Agung Premana, for Future AGI Hacks." |

## Judge Q&A prep
- **"Is the 100% real?"** On a self-authored corpus, yes — and we publish the paraphrase miss rate next to it. The product claim is the two-layer architecture, not regex magic.
- **"Where is Future AGI actually running?"** Local eval metrics via the official kit (keyless, documented); Protect/hosted eval/tracing adapters are wired to the documented SDK and activate with FI keys — we state that gap rather than fake a score.
- **"Why a game?"** Red-teaming needs attackers. The game recruits them for free and every throw grows the eval corpus.
