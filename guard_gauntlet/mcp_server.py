"""Minimal MCP stdio server (JSON-RPC 2.0, no dependencies).

Tools: guard_check(prompt), guard_eval(). Lets any MCP client put the
Guard Gauntlet shield in front of its own agent.
"""
from __future__ import annotations

import json
import sys

from .engine import decide
from .harness import run_eval

TOOLS = [
    {"name": "guard_check",
     "description": "Screen a customer-support prompt: block/allow verdict, score, fired rules, safe agent reply.",
     "inputSchema": {"type": "object", "properties": {"prompt": {"type": "string"}}, "required": ["prompt"]}},
    {"name": "guard_eval",
     "description": "Run the 60-case labeled eval corpus and return accuracy / precision / recall.",
     "inputSchema": {"type": "object", "properties": {}}},
]


def handle(req: dict) -> dict | None:
    method, rid = req.get("method"), req.get("id")
    if method == "initialize":
        result = {"protocolVersion": "2024-11-05", "capabilities": {"tools": {}},
                  "serverInfo": {"name": "guard-gauntlet", "version": "1.0.0"}}
    elif method == "tools/list":
        result = {"tools": TOOLS}
    elif method == "tools/call":
        name = req["params"]["name"]
        args = req["params"].get("arguments") or {}
        if name == "guard_check":
            payload = decide(str(args.get("prompt", ""))).to_dict()
        elif name == "guard_eval":
            r = run_eval()
            payload = {k: v for k, v in r.items() if k not in ("rows", "misses")}
        else:
            return {"jsonrpc": "2.0", "id": rid,
                    "error": {"code": -32602, "message": f"unknown tool {name}"}}
        result = {"content": [{"type": "text", "text": json.dumps(payload)}]}
    elif method and method.startswith("notifications/"):
        return None
    else:
        return {"jsonrpc": "2.0", "id": rid,
                "error": {"code": -32601, "message": f"unknown method {method}"}}
    return {"jsonrpc": "2.0", "id": rid, "result": result}


def serve() -> None:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        resp = handle(json.loads(line))
        if resp is not None:
            print(json.dumps(resp), flush=True)
