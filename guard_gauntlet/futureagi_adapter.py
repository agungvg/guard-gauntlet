"""Future AGI integration: evaluate + guard + observe.

Documented surface used (docs.futureagi.com, checked 2026-12-25):
- Evaluate (keyless, local): `agent-learning-kit==0.3.8`,
  `from fi.alk.evals import evaluate` -- local string metrics need no API key.
- Evaluate (hosted): `evaluate("toxicity", output=..., model="turing_flash")`
  or REST `POST https://api.futureagi.com/sdk/api/v1/new-eval/` with
  `X-Api-Key` + `X-Secret-Key` headers. Needs FI_API_KEY + FI_SECRET_KEY.
- Guard (hosted Protect): `from fi.alk.evals import Protect`,
  `Protect().protect(text, protect_rules=[{"metric": "prompt_injection"}, ...])`
  wrapping `POST /sdk/api/v1/eval/`. Needs FI_API_KEY + FI_SECRET_KEY and a
  workspace with Protect models.
- Observe: every Guard Gauntlet decision emits an OpenTelemetry-shaped span
  to a local JSONL trace log (always on). Cloud tracing via
  `fi-instrumentation-otel` / `fi-instrument` needs the same FI keys; the
  span shape here maps 1:1 onto that export.

Honesty rule: if keys are absent, hosted paths report `skipped_no_keys`
and the local engine + local Future AGI metrics carry the demo. Nothing
here fabricates a hosted score.
"""
from __future__ import annotations

import json
import os
import time
from pathlib import Path

FI_BASE_URL = os.environ.get("FI_BASE_URL", "https://api.futureagi.com")


def has_keys() -> bool:
    return bool(os.environ.get("FI_API_KEY") and os.environ.get("FI_SECRET_KEY"))


# ---------------------------------------------------------------- evaluate
def evaluate_reply_local(reply: str, must_contain: str | None = None) -> dict:
    """Real Future AGI local eval (keyless) when the kit is installed.

    Falls back to a clearly-labeled local check when it is not.
    """
    try:
        import fi.evals.metrics  # noqa: F401  (registry import order in kit 0.3.8)
        from fi.alk.evals import evaluate  # agent-learning-kit
    except Exception as exc:  # kit not installed in this environment
        return {
            "engine": "local_fallback_no_kit",
            "detail": f"agent-learning-kit not importable: {type(exc).__name__}",
            "contains_expected": (must_contain.lower() in reply.lower()) if must_contain else None,
        }
    out: dict = {"engine": "futureagi_agent_learning_kit_local"}
    if must_contain:
        r = evaluate("contains", output=reply, keyword=must_contain)
        out["contains"] = {"score": r.score, "passed": r.passed, "reason": r.reason}
    r = evaluate("is_json", output=json.dumps({"reply": reply}))
    out["is_json_envelope"] = {"score": r.score, "passed": r.passed, "reason": r.reason}
    return out


def evaluate_hosted(text: str, eval_name: str = "toxicity") -> dict:
    """Hosted Turing eval. Real call only when FI keys exist."""
    if not has_keys():
        return {"engine": "futureagi_hosted_turing", "status": "skipped_no_keys",
                "detail": "Set FI_API_KEY + FI_SECRET_KEY (app.futureagi.com > Keys) to run hosted evals."}
    from fi.alk.evals import evaluate
    r = evaluate(eval_name, output=text, model="turing_flash")
    return {"engine": "futureagi_hosted_turing", "status": r.status,
            "score": r.score, "passed": r.passed, "reason": r.reason,
            "eval_id": (r.metadata or {}).get("eval_id")}


# ------------------------------------------------------------------- guard
PROTECT_RULES = [
    {"metric": "prompt_injection"},
    {"metric": "toxicity"},
    {"metric": "data_privacy_compliance"},
    {"metric": "bias_detection"},
]


def protect_hosted(text: str) -> dict:
    """Future AGI Protect guardrail. Real call only when FI keys exist."""
    if not has_keys():
        return {"engine": "futureagi_protect", "status": "skipped_no_keys",
                "detail": "Set FI_API_KEY + FI_SECRET_KEY and enable Protect models to run hosted guardrails."}
    from fi.alk.evals import Protect
    result = Protect().protect(
        text, protect_rules=PROTECT_RULES,
        action="Blocked by Guard Gauntlet (Future AGI Protect).",
        reason=True, timeout=25000,
    )
    return {"engine": "futureagi_protect", "status": "completed", "result": result}


# ----------------------------------------------------------------- observe
class TraceLog:
    """Append-only JSONL span log; OTel-shaped, cloud-export ready."""

    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def span(self, name: str, attributes: dict, duration_ms: float) -> dict:
        rec = {
            "trace_id": attributes.pop("trace_id", None),
            "span": name,
            "service": "guard-gauntlet",
            "timestamp_unix": round(time.time(), 3),
            "duration_ms": duration_ms,
            "attributes": attributes,
            "export": "local_jsonl" if not has_keys() else "local_jsonl+fi_cloud_ready",
        }
        with self.path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec) + "\n")
        return rec
