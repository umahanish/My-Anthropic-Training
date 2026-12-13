"""A tiny local stand-in for the Claude Messages API, so the SDK tracing lab runs with no key and no network.

It answers every POST with a short text message (or one tool call, the first time tools are offered), and
remembers the headers it received so the lab can show the trace context the SDK sent.
Only for learning: it checks nothing and knows nothing.
"""
from __future__ import annotations

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

RECEIVED: list[dict] = []
MODEL = "claude-opus-5-5"  # fixed answers: the stand-in never echoes what it received
TOOL = "check_contract"


class _Handler(BaseHTTPRequestHandler):
    def do_POST(self) -> None:  # noqa: N802  (http.server naming)
        body = json.loads(self.rfile.read(int(self.headers.get("content-length", 0))) or b"{}")
        RECEIVED.append({"path": self.path, "headers": dict(self.headers), "body": body})
        last = body.get("messages", [{}])[-1].get("content")
        first_turn = isinstance(last, str)
        offered = {t.get("name") for t in body.get("tools", [])}
        if TOOL in offered and first_turn:
            content = [{"type": "tool_use", "id": "toolu_local1", "name": TOOL,
                        "input": {"vendor": "Nimbus Cloud Services"}}]
            stop = "tool_use"
        else:
            content = [{"type": "text", "text": '{"verdict": "PASS", "reason": "local stand-in"}'
                        if "Reply with JSON" in str(body.get("system", "")) else "Hello from the local stand-in."}]
            stop = "end_turn"
        out = json.dumps({"id": "msg_local1", "type": "message", "role": "assistant", "model": MODEL,
                          "content": content, "stop_reason": stop, "stop_sequence": None,
                          "usage": {"input_tokens": 25, "output_tokens": 7}}).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("request-id", "req_local1")
        self.send_header("content-length", str(len(out)))
        self.end_headers()
        self.wfile.write(out)

    def log_message(self, *args) -> None:  # keep the lab output clean
        pass


def start() -> str:
    """Start the stand-in on a free local port and return its base URL."""
    server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{server.server_port}"
