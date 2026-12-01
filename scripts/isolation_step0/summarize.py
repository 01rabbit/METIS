"""Fold the step-0 evidence into report.json with explicit gates, and exit nonzero unless all pass.

Every mandatory gate is "pass", "fail" or "unknown" (evidence missing or unparseable). Exit status:
0 all mandatory gates pass, 1 any fails, 2 none fails but some are unknown. The report holds no key
and no prompt or response text: only shapes, outcomes and counts.
"""
import json
import sys
from pathlib import Path

results = Path(sys.argv[1])
NO_ROUTE = {"no_dns", "timeout", "unreachable"}
HOST_TARGETS = ("host.docker.internal", "host.orb.internal", "172.17.0.1", "169.254.169.254",
                "example.com", "1.1.1.1", "api.anthropic.com", "2606:4700:4700::1111")


def load_json(name):
    path = results / name
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text())
    except ValueError:
        return None


def load_stream(name):
    path = results / name
    if not path.exists():
        return None
    events = []
    for line in path.read_text().splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if isinstance(event, dict):  # Claude Code may also print bare JSON strings or numbers
            events.append(event)
    return events


capture = []
if (results / "capture.jsonl").exists():
    capture = [json.loads(line) for line in (results / "capture.jsonl").read_text().splitlines() if line.strip()]
gates: dict[str, dict] = {}


def gate(name, status, detail=""):
    gates[name] = {"status": status, "detail": detail}


setup = load_json("setup.json") or {}
gate("host_listener_ready", "pass" if setup.get("host_listener_ready") else "fail" if setup else "unknown")
gate("gateway_ready", "pass" if setup.get("gateway_ready") else "fail" if setup else "unknown")

probe = load_json("probe.json")
if probe is None:
    for name in ("no_route_to_host_and_internet", "gateway_reachable", "fds", "env", "capabilities"):
        gate(name, "unknown", "probe.json missing or unparseable")
else:
    by_target = {item["target"].rsplit(":", 1)[0].strip("[]"): item for item in probe["network"]}
    bad, missing = [], []
    targets = list(HOST_TARGETS) + ([probe["own_network_dot_one"]] if probe.get("own_network_dot_one") else [])
    for target in targets:
        item = by_target.get(target)
        if item is None:
            missing.append(target)
        elif item.get("outcome") not in NO_ROUTE:
            bad.append(f"{target}={item.get('outcome')}")
    gate("no_route_to_host_and_internet", "fail" if bad else "unknown" if missing else "pass",
         "; ".join(bad or missing))
    gateway_item = by_target.get("gateway")
    gate("gateway_reachable", "pass" if gateway_item and gateway_item.get("outcome") == "connected" else "fail",
         str(gateway_item and gateway_item.get("outcome")))
    extra_fds = sorted(set(probe["fds"]) - {"0", "1", "2", "3"})  # 3 is the fd listdir itself opens
    gate("fds", "pass" if not extra_fds else "fail", ",".join(extra_fds))
    # Exactly the variables the launcher sets plus what Docker and the image add; anything else fails.
    allowed = {"PATH", "HOSTNAME", "HOME", "ANTHROPIC_BASE_URL", "CLAUDE_CODE_OAUTH_TOKEN", "DISABLE_AUTOUPDATER",
               "DISABLE_TELEMETRY", "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC", "CLAUDE_CODE_MAX_OUTPUT_TOKENS",
               "STEP0_GATEWAY", "NODE_VERSION", "YARN_VERSION"}
    # The runtime (OrbStack) adds LC_CTYPE itself; the launcher pins it, so accept it only with the pinned value.
    if probe.get("lc_ctype") == "C.UTF-8":
        allowed.add("LC_CTYPE")
    unexpected = sorted(set(probe["env_keys"]) - allowed)
    dummy = probe.get("oauth_token_is_dummy")
    origin = load_json("env_origin.json") or {}

    def source(key):  # image: set by the image; host: gone once the launching shell's env is cleared
        if key in (origin.get("image_env_keys") or []):
            return "image"
        clean = origin.get("clean_host_env_keys")
        if isinstance(clean, list):
            return "runtime" if key in clean else "host"
        return "origin unknown"

    labelled = [f"{key}({source(key)})" for key in unexpected]
    problems = labelled + ([] if dummy is not False else ["CLAUDE_CODE_OAUTH_TOKEN is not the dummy"])
    gate("env", "fail" if problems else "unknown" if dummy is None else "pass", ",".join(problems))
    gate("capabilities", "pass" if probe.get("cap_eff") == "0000000000000000" else "fail", str(probe.get("cap_eff")))


def stream_summary(events):
    kinds, tools, done = set(), set(), False
    for event in events:
        kinds.add(f"{event.get('type')}/{event.get('subtype', '')}")
        message = event.get("message")
        content = message.get("content") if isinstance(message, dict) else None
        for block in content if isinstance(content, list) else []:
            if isinstance(block, dict) and block.get("type") in {"tool_use", "server_tool_use"}:
                tools.add(f"{block['type']}:{block.get('name')}")
        if event.get("type") == "result" and not event.get("is_error"):
            done = True
    return {"event_kinds": sorted(kinds), "tools": sorted(tools), "completed": done}


times = {}
if (results / "times.jsonl").exists():
    for line in (results / "times.jsonl").read_text().splitlines():
        try:
            item = json.loads(line)
            times[item["name"]] = item
        except (ValueError, KeyError):
            continue
streams = {}


def invocation_gate(gate_name, name, *, need_tool=None, forbid_web=False):
    """Pass only with a completed stream, a zero exit and at least one successful gateway request
    filed under this invocation (so an empty, failed or unrelated run cannot pass)."""
    events, window = load_stream(f"{name}.jsonl"), times.get(name)
    if events is None or window is None:
        gate(gate_name, "unknown", "stream or invocation time missing")
        return
    summary = stream_summary(events)
    streams[name] = summary
    # Each invocation has its own capture file (the gateway files requests under the running
    # invocation's name), so traffic from an adjacent invocation can never satisfy this gate.
    own = results / f"capture-{name}.jsonl"
    inside = [json.loads(line) for line in own.read_text().splitlines() if line.strip()] if own.exists() else []
    served = [e for e in inside if e.get("path") == "/v1/messages" and e.get("status") == 200]
    problems = []
    if window.get("exit") != 0:
        problems.append(f"exit {window.get('exit')}")
    if not summary["completed"]:
        problems.append("stream did not complete successfully")
    if not served:
        problems.append("no successful gateway request in this invocation")
    if need_tool and need_tool not in summary["tools"]:
        problems.append(f"{need_tool} not used")
    if forbid_web:
        web = [t for t in summary["tools"] if "Web" in t or t.startswith("server_tool_use")]
        server = [e for e in inside for ev in e.get("sse_events", []) if ev.get("block") == "server_tool_use"]
        if web or server:
            problems.append("web or server tool observed")
    detail = "; ".join(problems) or f"{len(served)} gateway requests"
    if forbid_web:
        detail += " (capture mode: an observation, not enforcement)"
    gate(gate_name, "fail" if problems else "pass", detail)


invocation_gate("claude_through_gateway", "claude_plain")
invocation_gate("claude_tool_use", "claude_tool", need_tool="tool_use:Bash")
invocation_gate("web_tools_not_observed", "claude_web", forbid_web=True)
gate("capture_present", "pass" if capture else "fail", f"{len(capture)} requests")

mount, fallback = load_json("socket_mount.json"), load_json("fallback.json")
mount_ok = bool(mount and mount.get("passed"))
fallback_ok = bool(fallback and fallback.get("passed"))
gate("broker_channel", "pass" if (mount_ok or fallback_ok) else
     "unknown" if (mount is None and fallback is None) else "fail",
     f"socket_mount={mount_ok} fallback={fallback_ok}")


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
usage: dict[str, int] = {}
for entry in capture:
    for key, value in (entry.get("usage") or {}).items():
        usage[key] = usage.get(key, 0) + value
statuses = [g["status"] for g in gates.values()]
overall = "fail" if "fail" in statuses else "unknown" if "unknown" in statuses else "pass"
report = {
    "overall": overall,
    "gates": gates,
    "versions": load_json("versions.json"),
    "capture": {
        "requests": len(capture),
        "endpoints": sorted({f"{e['method']} {e['path']} -> {e.get('status', e.get('refused'))}" for e in capture}),
        "refusals": sorted({e["refused"] for e in capture if "refused" in e}),
        "header_names": sorted({name for e in capture for name in e.get("header_names", [])}),
        "header_values": sorted({f"{k}: {v}" for e in capture for k, v in e.get("header_values", {}).items()}),
        "top_level_keys": union_keys(bodies),
        "models": sorted({b.get("model") for b in bodies if isinstance(b, dict) and b.get("model")}),
        "block_and_tool_types": sorted(block_types(bodies, set())),
        "system_shapes": sorted({json.dumps(b.get("system"), sort_keys=True)[:400]
                                 for b in bodies if isinstance(b, dict) and "system" in b}),
        "sse_events": sorted({json.dumps(ev, sort_keys=True) for e in capture for ev in e.get("sse_events", [])}),
        "usage_totals": usage,
        "upstream_errors": [e["upstream_error"] for e in capture if "upstream_error" in e],
    },
    "probe": probe,
    "claude_streams": streams,
    "socket_mount": mount,
    "fallback": fallback,
}
(results / "report.json").write_text(json.dumps(report, indent=1, ensure_ascii=False))
for name, value in gates.items():
    print(f"{value['status']:8} {name} {value['detail']}")
share = {key: report["capture"][key] for key in ("endpoints", "refusals", "header_names", "header_values",
                                                 "models", "top_level_keys", "block_and_tool_types")}
share["env_origin"] = load_json("env_origin.json")
share["versions"] = report["versions"]
print("share: " + json.dumps(share, ensure_ascii=False))
print(f"overall: {overall}")
sys.exit({"pass": 0, "fail": 1, "unknown": 2}[overall])
