"""Step-0 capture gateway: a reverse proxy for the Anthropic Messages API.

It runs in its own container, adds the real API key (from the environment, never logged)
and forwards to api.anthropic.com. It records the *shape* of every request and response
(paths, header names, beta values, JSON keys and block types; never text, never the key),
so the allow list in plan section 3.8 can be built from what Claude Code really sends.
Capture mode only: it does not enforce the allow list yet.
"""
import http.client
import json
import os
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

UPSTREAM = "api.anthropic.com"
KEY = os.environ.get("STEP0_REAL_KEY", "")
LOG = os.environ.get("STEP0_LOG", "/log/capture.jsonl")
DROP = {"host", "x-api-key", "authorization", "accept-encoding", "content-length", "connection"}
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


def record(entry):
    entry["at"] = time.time()
    with _lock, open(LOG, "a", encoding="utf-8") as handle:
        handle.write(json.dumps(entry, sort_keys=True) + "\n")


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *args):  # keep stdout quiet
        pass

    def _forward(self):
        length = int(self.headers.get("content-length") or 0)
        body = self.rfile.read(length) if length else b""
        entry = {"method": self.command, "path": self.path.split("?")[0],
                 "header_names": sorted(name.lower() for name in self.headers),
                 "header_values": {name.lower(): value for name, value in self.headers.items()
                                   if name.lower() in KEEP_VALUES},
                 "content_encoding": self.headers.get("content-encoding"),
                 "transfer_encoding": self.headers.get("transfer-encoding"), "body_bytes": len(body)}
        try:
            entry["body_shape"] = shape(json.loads(body)) if body else None
        except ValueError:
            entry["body_shape"] = "not-json"
        headers = {name: value for name, value in self.headers.items() if name.lower() not in DROP}
        headers["x-api-key"] = KEY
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
                            if "usage" in data or "usage" in (data.get("message") or {}):
                                item["usage"] = True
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

    do_POST = do_GET = do_PUT = do_DELETE = do_HEAD = _forward


if __name__ == "__main__":
    if not KEY:
        sys.exit("STEP0_REAL_KEY is not set")
    ThreadingHTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
