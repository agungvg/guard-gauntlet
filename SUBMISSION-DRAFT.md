# Future AGI Hacks — Submission Draft (DO NOT submit until Lyso taps)

- **Event:** Future AGI Hacks — https://spaces.geekroom.co.in/hackathons/future-agi-hacks
- **Register deadline:** 31 Dec 2026 · **Submit deadline:** 7 Jan 2027 · **Pool:** $5,000
- **Team:** Solo — Agung Premana (Lyso), Indonesia
- **GitHub:** agungvg · **Telegram:** @agungvg · **X:** @Agv992
- **Track:** Customer support & experience (secondary: Real business problems / Open innovation)

## Form fields (copy-ready)

**Project name**
```
Guard Gauntlet
```

**Tagline**
```
Throw the prompt. Watch the shield decide.
```

**Short description**
```
A playable guardrail arena for customer-support AI agents. Visitors throw tricky support prompts at an agent, predict BLOCK or ALLOW, and watch guardrail rules, eval scores and trace spans decide — in under 10 seconds, no signup. Under the game: a deterministic guard engine, a 60-case labeled eval harness, and observability traces, wired to Future AGI for Protect guardrails, evaluations and tracing.
```

**Problem**
```
Support agents fail in plain English: prompt injection, other-customer PII leaks, refund fraud, secret extraction. Teams ship agents with no guardrail, no eval set, and no trace of why a reply went out.
```

**Solution / how Future AGI is used (mandatory-use answer)**
```
Guard: Future AGI Protect (prompt_injection, toxicity, data_privacy_compliance, bias_detection) as semantic layer 2 behind a deterministic shield. Evaluate: agent-learning-kit local metrics run keyless today; hosted Turing evals plug into the same 60-case harness. Observe: every decision emits an OpenTelemetry-shaped trace span ready for Future AGI tracing. Honest status: hosted Protect/Turing need FI_API_KEY + FI_SECRET_KEY from a free Future AGI account — adapter is wired to the documented SDK and reports skipped_no_keys until provisioned; no hosted score is claimed.
```

**Tech stack**
```
Python (zero-dep core), static HTML/CSS/JS web arena, MCP stdio server, Future AGI agent-learning-kit, ffmpeg/PIL demo video
```

**Links** (fill after publish verification)
```
Repo: https://github.com/agungvg/guard-gauntlet
Live demo: https://guard-gauntlet.vercel.app
Video: demo.mp4 (104s, 1280x720) — upload to form / YouTube by Lyso's hand
```

**Evidence numbers**
```
Corpus eval 60/60 (accuracy/precision/recall 1.00, 0 false blocks, reply safety 60/60); held-out paraphrase probes 6/12 published honestly; tests 11/11; median decision <0.1ms.
```

## Remaining steps before deadlines
1. **By 31 Dec 2026:** Lyso registers on Geek Room Spaces (solo, Indonesia) — agent does not register.
2. **Future AGI keys (Lyso's hand, ~5 min):** create free account at app.futureagi.com → Keys → Add API Key → copy API key + secret key → set `FI_API_KEY`/`FI_SECRET_KEY` locally → run `python3 -m guard_gauntlet check "…" --hosted` → paste real Protect/Turing output into README evidence. Never paste keys in chat/repo.
3. **By 7 Jan 2027:** submit form with fields above + video upload; verify repo/demo links live first.
