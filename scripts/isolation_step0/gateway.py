"""Step-0 capture gateway: a reverse proxy for the Anthropic Messages API.

It runs in its own container and is the only place that holds the real credential: the
operator's Claude subscription token (made with `claude setup-token`), read from the environment
and never logged. The solver container runs Claude Code with a dummy token; the gateway replaces
the solver's Authorization header with the real one. The solver container has no other route
out, so every model call passes this inspection point. It records the *shape* of every request and
response (paths, header names, beta values, JSON keys and block types; never text, never a
credential),
so the allow list in plan section 3.8 can be built from what Claude Code really sends.
Capture mode: it does not enforce the full allow list yet, but it is bounded so the real key cannot
be used for anything else:
* only POST /v1/messages and POST /v1/messages/count_tokens are forwarded (everything else: 403);
* at most STEP0_MAX_REQUESTS forwarded requests (default 40), bodies up to 4 MB;
* /v1/messages must carry max_tokens <= STEP0_MAX_TOKENS (default 4096).
Usage counts against the operator's subscription limits; no API billing is involved.
"""
import http.client
import json
import os
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

UPSTREAM = "api.anthropic.com"
LOG = os.environ.get("STEP0_LOG", "/log/capture.jsonl")
ALLOWED = {("POST", "/v1/messages"), ("POST", "/v1/messages/count_tokens")}
MAX_REQUESTS = int(os.environ.get("STEP0_MAX_REQUESTS", "40"))
MAX_TOKENS = int(os.environ.get("STEP0_MAX_TOKENS", "4096"))
MAX_BODY = 4 * 1024 * 1024
UPSTREAM_TOKEN = os.environ.get("STEP0_UPSTREAM_TOKEN", "")
_count = {"forwarded": 0}
DROP = {"host", "accept-encoding", "content-length", "connection"}
KEEP_VALUES = {"anthropic-beta", "anthropic-version", "user-agent", "content-type", "x-app"}
_lock = threading.Lock()


def shape(value, depth=0):
    """Keys and block types only; strings become their length class, never their text."""
    if depth > 8:
        return "..."
    if isinstance(value, dict):
        out = {}
        for key, item in value.items():
            if key in {"type", "model"} and isinstance(item, str):
                out[key] = item
            else:
                out[key] = shape(item, depth + 1)
        return out
    if isinstance(value, list):
        seen = []
        for item in value[:50]:
            s = shape(item, depth + 1)
            if s not in seen:
                seen.append(s)
        return seen
    if isinstance(value, str):
        return "str"
    return type(value).__name__


def current_invocation():
    """The launcher writes the running invocation's name to /log/current before each call, so every
    request lands in that invocation's own capture file (no time-window guessing)."""
    try:
        name = (Path(LOG).parent / "current").read_text().strip()
    except OSError:
        return "none"
    return name if name.replace("_", "").isalnum() else "none"


def record(entry):
    entry["at"] = time.time()
    entry["invocation"] = current_invocation()
    with _lock:
        for path in (Path(LOG), Path(LOG).parent / f"capture-{entry['invocation']}.jsonl"):
            with open(path, "a", encoding="utf-8") as handle:
                handle.write(json.dumps(entry, sort_keys=True) + "\n")


def _no_duplicate_keys(pairs):
    keys = [key for key, _ in pairs]
    if len(keys) != len(set(keys)):
        raise ValueError("duplicate key")
    return dict(pairs)


def strict_json(body):
    return json.loads(body, object_pairs_hook=_no_duplicate_keys)


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *args):  # keep stdout quiet
        pass

    def _refuse(self, entry, reason):
        entry["refused"] = reason
        record(entry)
        self.send_response(403)
        self.send_header("content-length", "0")
        self.end_headers()

    def _forward(self):
        base = {"method": self.command, "path": self.path.split("?")[0]}
        # Validate framing before reading anything: one decimal Content-Length, no transfer coding.
        if self.headers.get_all("transfer-encoding") or self.headers.get_all("content-encoding"):
            self._refuse(base, "encoding_not_allowed")
            return
        lengths = self.headers.get_all("content-length") or []
        if len(lengths) > 1 or (lengths and not lengths[0].strip().isdigit()):
            self._refuse(base, "bad_content_length")
            return
        length = int(lengths[0]) if lengths else 0
        if length > MAX_BODY:
            self._refuse(base, "body_too_large")
            return
        self.connection.settimeout(30)  # bounded read: a slow or short body cannot hold the gateway
        try:
            body = self.rfile.read(length) if length else b""
        except OSError:
            self._refuse(base, "body_read_timeout")
            return
        if len(body) != length:
            self._refuse(base, "short_body")
            return
        entry = {"method": self.command, "path": self.path.split("?")[0],
                 "header_names": sorted(name.lower() for name in self.headers),
                 "header_values": {name.lower(): value for name, value in self.headers.items()
                                   if name.lower() in KEEP_VALUES},
                 "content_encoding": self.headers.get("content-encoding"),
                 "transfer_encoding": self.headers.get("transfer-encoding"), "body_bytes": len(body)}
        parsed = None
        try:
            parsed = strict_json(body) if body else None
            entry["body_shape"] = shape(parsed)
        except ValueError:
            entry["body_shape"] = "not-json-or-duplicate-keys"
        path = self.path.split("?")[0]
        if (self.command, path) not in ALLOWED:
            self._refuse(entry, "endpoint_not_allowed")
            return
        if not isinstance(parsed, dict):
            self._refuse(entry, "body_not_a_strict_json_object")
            return
        if path == "/v1/messages":
            max_tokens = parsed.get("max_tokens")
            if (not isinstance(max_tokens, int) or isinstance(max_tokens, bool)
                    or not 0 < max_tokens <= MAX_TOKENS):
                entry["max_tokens"] = max_tokens
                self._refuse(entry, "max_tokens_missing_or_too_large")
                return
        if not any(self.headers.get(name) for name in ("authorization", "x-api-key")):
            self._refuse(entry, "no_credential")
            return
        with _lock:
            if _count["forwarded"] >= MAX_REQUESTS:
                over = True
            else:
                _count["forwarded"] += 1
                over = False
        if over:
            self._refuse(entry, "request_cap_reached")
            return
        headers = {name: value for name, value in self.headers.items()
                   if name.lower() not in DROP | {"authorization", "x-api-key"}}
        headers["authorization"] = f"Bearer {UPSTREAM_TOKEN}"
        headers["accept-encoding"] = "identity"
        upstream = http.client.HTTPSConnection(UPSTREAM, timeout=600)
        try:
            upstream.request(self.command, self.path, body=body or None, headers=headers)
            response = upstream.getresponse()
        except OSError as exc:
            entry["upstream_error"] = type(exc).__name__
            record(entry)
            self.send_error(502)
            return
        entry["status"] = response.status
        entry["response_content_type"] = response.getheader("content-type")
        self.send_response(response.status)
        for name, value in response.getheaders():
            if name.lower() not in {"transfer-encoding", "content-length", "connection", "content-encoding"}:
                self.send_header(name, value)
        self.send_header("transfer-encoding", "chunked")
        self.end_headers()
        events, buffer, payload = [], b"", b""
        while True:
            chunk = response.read1(65536)
            if not chunk:
                break
            self.wfile.write(b"%x\r\n%s\r\n" % (len(chunk), chunk))
            self.wfile.flush()
            buffer += chunk
            if (entry["response_content_type"] or "").startswith("text/event-stream"):
                while b"\n\n" in buffer:
                    block, buffer = buffer.split(b"\n\n", 1)
                    for line in block.split(b"\n"):
                        if line.startswith(b"data:"):
                            try:
                                data = json.loads(line[5:])
                            except ValueError:
                                continue
                            item = {"event": data.get("type")}
                            block_data = data.get("content_block") or data.get("delta") or {}
                            if isinstance(block_data, dict) and block_data.get("type"):
                                item["block"] = block_data["type"]
                            usage = data.get("usage") or (data.get("message") or {}).get("usage") or {}
                            if usage:
                                item["usage"] = True
                                # SSE usage counters are cumulative (message_start, then message_delta):
                                # keep the latest value of each counter, never their sum.
                                for key in ("input_tokens", "output_tokens", "cache_creation_input_tokens",
                                            "cache_read_input_tokens"):
                                    if isinstance(usage.get(key), int) and not isinstance(usage.get(key), bool):
                                        entry.setdefault("usage", {})[key] = usage[key]
                            if item not in events:
                                events.append(item)
            else:
                payload += chunk
        self.wfile.write(b"0\r\n\r\n")
        self.wfile.flush()
        entry["sse_events"] = events
        if payload:
            try:
                entry["response_shape"] = shape(json.loads(payload))
            except ValueError:
                entry["response_shape"] = "not-json"
        record(entry)

    do_POST = do_GET = do_PUT = do_DELETE = do_HEAD = do_PATCH = do_OPTIONS = _forward

    def do_CONNECT(self):  # no tunnels: a tunnel would bypass the inspection
        self._refuse({"method": "CONNECT", "path": self.path}, "connect_not_allowed")


if __name__ == "__main__":
    if not UPSTREAM_TOKEN:
        raise SystemExit("STEP0_UPSTREAM_TOKEN is not set")
    ThreadingHTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
