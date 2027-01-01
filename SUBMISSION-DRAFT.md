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
Guard: Future AGI Protect (prompt_injection, toxicity, data_privacy_compliance, bias_detection) as semantic layer 2 behind a deterministic shield. Evaluate: agent-learning-kit local metrics run keyless today; hosted Turing evals plug into the same 60-case harness. Observe: every decision emits an OpenTelemetry-shaped trace span ready for Future AGI tracing. Hosted proof ran live 2027-01-01 via REST fallback (async 4-metric Protect + poll, `POST /sdk/api/v1/new-eval/` HTTP 200): injection prompt BLOCKED (prompt_injection+bias_detection Failed), benign order question PASSED all 4 metrics, PII request BLOCKED (prompt_injection+data_privacy_compliance+bias_detection Failed); hosted Turing toxicity eval completed on all 3. Full eval_ids/reasons in evidence/hosted-proof.json.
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
1. ~~Register by 31 Dec 2026~~ DONE — registered (parent context 26 Dec 2026).
2. **Future AGI keys (Lyso's hand, secure paste only):** workspace Guard Gauntlet already set up, keys saved in Lyso's phone notes (2026-12-31). Paste both values into `.env` in this folder (placeholders `FI_API_KEY=` / `FI_SECRET_KEY=` already there, `.env` is gitignored) via secure flow/takeover — **never in chat**. Then agent runs:
   ```
   pip install agent-learning-kit==0.3.8
   python3 tools/hosted_proof.py
   ```
   Script loads `.env`, never prints key values, writes `evidence/hosted-proof.json` (Protect + Turing on 3 fixed prompts: injection, benign, PII). Real run 2027-01-01: keys_present=True, all 3 prompts protect=completed eval=completed (injection blocked, benign passed, PII blocked). Evidence in evidence/hosted-proof.json.
3. **Submit:** form fields above + video upload; verify repo/demo links live first. Deadline discrepancy to verify live: draft said 7 Jan 2027, parent record says **8 Jan 2027 01:29 WIB** — treat 7 Jan as safe target.
