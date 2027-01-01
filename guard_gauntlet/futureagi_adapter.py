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
import urllib.request
import urllib.error
from concurrent.futures import ThreadPoolExecutor, as_completed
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
    try:
        from fi.alk.evals import evaluate
        r = evaluate(eval_name, output=text, model="turing_flash")
        return {"engine": "futureagi_hosted_turing", "status": r.status,
                "score": r.score, "passed": r.passed, "reason": r.reason,
                "eval_id": (r.metadata or {}).get("eval_id")}
    except Exception:
        ev = _rest_new_eval(eval_name, text)
        return {"engine": "futureagi_hosted_turing_rest", "status": "completed",
                "score": 1.0 if ev["passed"] else 0.0, "passed": ev["passed"],
                "reason": ev["reason"], "eval_id": ev["eval_id"],
                "http_status": ev["http_status"]}



# ------------------------------------------------------------- REST fallback
def _rest_new_eval(eval_name: str, text: str, timeout: float = 90) -> dict:
    """POST /sdk/api/v1/new-eval/ (verified live 2027-01-01, HTTP 200).

    prompt_injection takes inputs.input; other metrics take inputs.output.
    Polls while the API reports a pending/processing state.
    """
    key = "input" if eval_name == "prompt_injection" else "output"
    body = json.dumps({"eval_name": eval_name, "inputs": {key: text},
                       "model": "turing_flash"}).encode()
    headers = {"X-Api-Key": os.environ["FI_API_KEY"],
               "X-Secret-Key": os.environ["FI_SECRET_KEY"],
               "Content-Type": "application/json"}
    deadline = time.time() + timeout
    while True:
        req = urllib.request.Request(FI_BASE_URL + "/sdk/api/v1/new-eval/",
                                     data=body, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                payload = json.loads(r.read().decode())
                http = r.status
        except urllib.error.HTTPError as e:
            payload = json.loads(e.read().decode() or "{}")
            http = e.code
        evs = []
        try:
            evs = payload["result"][0]["evaluations"]
        except Exception:
            pass
        if evs:
            ev = evs[0]
            return {"name": ev.get("name", eval_name), "output": ev.get("output"),
                    "passed": ev.get("output") == "Passed",
                    "reason": ev.get("reason"), "runtime_ms": ev.get("runtime"),
                    "eval_id": ev.get("eval_id"), "http_status": http}
        state = str(payload.get("status") or payload.get("state") or "").lower()
        if state in ("pending", "processing", "queued", "running") and time.time() < deadline:
            time.sleep(2)
            continue
        raise RuntimeError(f"new-eval {eval_name} HTTP {http}: {str(payload)[:300]}")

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
    try:
        from fi.alk.evals import Protect
        result = Protect().protect(
            text, protect_rules=PROTECT_RULES,
            action="Blocked by Guard Gauntlet (Future AGI Protect).",
            reason=True, timeout=25000,
        )
        return {"engine": "futureagi_protect", "status": "completed", "result": result}
    except Exception:
        # REST fallback: run the 4 Protect metrics async, poll futures.
        rules = {}
        with ThreadPoolExecutor(max_workers=4) as ex:
            futs = {ex.submit(_rest_new_eval, r["metric"], text): r["metric"]
                    for r in PROTECT_RULES}
            for fut in as_completed(futs):
                rules[futs[fut]] = fut.result()
        blocked = [m for m, ev in rules.items() if not ev["passed"]]
        return {"engine": "futureagi_protect_rest", "status": "completed",
                "blocked": bool(blocked), "blocked_by": sorted(blocked),
                "rules": rules}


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
