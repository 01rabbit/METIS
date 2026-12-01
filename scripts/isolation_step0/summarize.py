"""Fold the gateway capture and test outputs into one report without secrets or text."""
import json
import sys
from pathlib import Path

results = Path(sys.argv[1])
capture = [json.loads(line) for line in (results / "capture.jsonl").read_text().splitlines() if line.strip()] \
    if (results / "capture.jsonl").exists() else []


def union_keys(shapes):
    keys = set()
    for item in shapes:
        if isinstance(item, dict):
            keys.update(item)
    return sorted(keys)


def block_types(value, found):
    if isinstance(value, dict):
        if isinstance(value.get("type"), str):
            found.add(value["type"])
        for item in value.values():
            block_types(item, found)
    elif isinstance(value, list):
        for item in value:
            block_types(item, found)
    return found


bodies = [entry.get("body_shape") for entry in capture]
report = {
    "requests": len(capture),
    "endpoints": sorted({f"{e['method']} {e['path']} -> {e.get('status')}" for e in capture}),
    "header_names": sorted({name for e in capture for name in e["header_names"]}),
    "header_values": sorted({f"{k}: {v}" for e in capture for k, v in e["header_values"].items()}),
    "content_encodings": sorted({str(e.get("content_encoding")) for e in capture}),
    "top_level_keys": union_keys(bodies),
    "models": sorted({b.get("model") for b in bodies if isinstance(b, dict) and b.get("model")}),
    "block_and_tool_types": sorted(block_types(bodies, set())),
    "tool_shapes": [b.get("tools") for b in bodies if isinstance(b, dict) and b.get("tools")][:1],
    "system_shapes": sorted({json.dumps(b.get("system"), sort_keys=True)[:400]
                             for b in bodies if isinstance(b, dict) and "system" in b}),
    "sse_events": sorted({json.dumps(ev, sort_keys=True) for e in capture for ev in e.get("sse_events", [])}),
    "upstream_errors": [e["upstream_error"] for e in capture if "upstream_error" in e],
}
for name in ("probe", "socket_mount", "fallback", "versions"):
    path = results / f"{name}.json"
    if path.exists():
        try:
            report[name] = json.loads(path.read_text())
        except ValueError:
            report[name] = path.read_text()[-2000:]
for name in ("claude_plain", "claude_tool", "claude_web"):
    path = results / f"{name}.jsonl"
    if path.exists():
        kinds, tools, ok = set(), set(), False
        for line in path.read_text().splitlines():
            try:
                event = json.loads(line)
            except ValueError:
                continue
            kinds.add(f"{event.get('type')}/{event.get('subtype', '')}")
            for block in (event.get("message") or {}).get("content", []) or []:
                if isinstance(block, dict) and block.get("type") in {"tool_use", "server_tool_use"}:
                    tools.add(f"{block['type']}:{block.get('name')}")
            if event.get("type") == "result" and not event.get("is_error"):
                ok = True
        report[name] = {"event_kinds": sorted(kinds), "tools": sorted(tools), "completed": ok}
(results / "report.json").write_text(json.dumps(report, indent=1, ensure_ascii=False))
print(json.dumps(report, indent=1, ensure_ascii=False))
