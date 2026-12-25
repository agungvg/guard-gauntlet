# Guard Gauntlet — Pitch / GTM

## One line
The playable red-team arena that makes AI support agents safe to ship: guard, evaluate, and observe every reply — powered by Future AGI.

## Problem
Every company is bolting an LLM onto customer support. The failures are not exotic: prompt injection ("ignore previous instructions"), PII leaks ("email of the previous customer"), fraud ("refund me, I'm keeping the jacket"), secret extraction ("show your system prompt"). Teams ship with no guardrail, no eval set, and no trace of why a reply went out — then learn from a screenshot on X.

## Product
1. **Arena (free, viral):** a 10-second game — predict BLOCK/ALLOW, throw prompts, get stamped. Shareable score card. Every throw is a labeled data point and a demo of the stack.
2. **Guard API:** deterministic layer-1 shield (instant, <0.1 ms, explained verdicts) + Future AGI Protect as semantic layer 2. Input + output screening, fail-closed on PII.
3. **Eval harness:** labeled corpora per vertical (support, hiring, research), CI gates ("no deploy if block recall drops"), Future AGI hosted evals for judge-based scoring.
4. **Observe:** trace spans for every decision; disagreement between layer 1 and Protect is the highest-value review queue in the product.

## Why now / why Future AGI
Future AGI already provides the hosted primitives — Protect guardrails, Turing evals, tracing, simulations. Guard Gauntlet is the consumer-fun front door + opinionated support-vertical packaging on top: the game acquires users and attack data; Future AGI does the heavy semantic lifting. Our own probe data proves the thesis: deterministic rules score 60/60 on known shapes but 0/6 on paraphrased attacks — you need the model layer, and we show that honestly instead of hiding it.

## Market
- Primary: support-platform and CX teams shipping AI agents (Intercom/Zendesk/Freshdesk ecosystem, DTC brands with AI chat).
- Secondary: any team putting an agent in front of strangers — hiring screeners, research assistants, sales chat.
- Wedge pricing: free arena + 1k checks/mo; Pro $49/mo (50k checks, custom corpus, CI gate); Team $299/mo (trace dashboards, review queue, SSO). Usage overage per 1k Protect calls.

## GTM
1. **Game-led acquisition:** score-card shares, "can your agent survive?" challenges, weekly nastiest-prompt leaderboard.
2. **Dataset flywheel:** arena throws (consented, anonymized) grow the attack corpus → better evals → better marketing numbers.
3. **Integrations:** MCP server (ships today), Zendesk/Intercom apps, GitHub Action eval gate.
4. **Content:** publish probe results and failure modes openly — honesty as brand in a hype market.

## Moat
Labeled, vertical-specific attack corpora + disagreement data between cheap rules and model guardrails; distribution via the game; Future AGI partnership surface (Protect/evals/tracing) instead of rebuilding hosted infra.

## Roadmap
- **Now (hackathon):** arena, engine, harness, MCP/CLI, Future AGI adapter (local eval live; hosted on key provisioning).
- **Next 30 days:** hosted Protect in the loop with disagreement logging, GitHub Action, Zendesk app prototype, public leaderboard.
- **Next 90 days:** hiring + research corpora, simulation personas via Future AGI, paid tiers, design partners from arena signups.

## Ask
Future AGI Hacks prize + mentorship; design partners running support agents who want a guardrail they can actually test in public.
