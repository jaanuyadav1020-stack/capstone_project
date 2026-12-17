"""Dependency-free local HTTP server for employee policy questions."""
from __future__ import annotations

import json
import logging
import math
import os
import threading
import time
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from bot.core import chat

ROOT = Path(__file__).resolve().parents[1]
LOG = logging.getLogger("assistant")
LOCK = threading.Lock()
METRICS = {"chat_requests": 0, "handoffs": 0, "errors": 0, "latencies_ms": []}
MAX_BODY = 16_384


class Handler(BaseHTTPRequestHandler):
    server_version = "EmployeeAssistant/0.13"

    def log_message(self, fmt: str, *args: object) -> None:
        LOG.info("client=%s %s", self.client_address[0], fmt % args)

    def _send(self, status: int, payload: object, content_type: str = "application/json; charset=utf-8") -> None:
        body = payload if isinstance(payload, bytes) else json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _body(self) -> dict:
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if size < 1 or size > MAX_BODY:
                raise ValueError
            body = json.loads(self.rfile.read(size))
            if not isinstance(body, dict):
                raise ValueError
            return body
        except (ValueError, json.JSONDecodeError):
            raise ValueError("Expected a JSON object within the 16 KB request limit.")

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        if parsed.path == "/healthz":
            self._send(200, {"status": "ok"})
        elif parsed.path == "/metrics":
            with LOCK:
                latencies = list(METRICS["latencies_ms"])
                metrics = {key: value for key, value in METRICS.items() if key != "latencies_ms"}
            ordered = sorted(latencies)
            p95 = ordered[min(len(ordered) - 1, math.ceil(len(ordered) * 0.95) - 1)] if ordered else 0.0
            self._send(200, {**metrics, "latency_sample_count": len(ordered), "latency_p50_ms": ordered[len(ordered) // 2] if ordered else 0.0, "latency_p95_ms": p95, "model_cost_usd": None})
        elif parsed.path == "/":
            self._send(200, (ROOT / "web" / "index.html").read_bytes(), "text/html; charset=utf-8")
        elif parsed.path == "/dashboard":
            self._send(200, (ROOT / "web" / "dashboard.html").read_bytes(), "text/html; charset=utf-8")
        else:
            self._send(404, {"error": {"code": "not_found", "message": "Route not found."}, "request_id": str(uuid.uuid4())})

    def do_POST(self) -> None:  # noqa: N802
        request_id = str(uuid.uuid4())
        started = time.perf_counter()
        try:
            body = self._body()
        except ValueError as exc:
            self._send(400, {"error": {"code": "invalid_request", "message": str(exc)}, "request_id": request_id})
            return
        if self.path == "/api/chat":
            message = body.get("message")
            if not isinstance(message, str):
                self._send(400, {"error": {"code": "invalid_request", "message": "message must be a string."}, "request_id": request_id})
                return
            context = body.get("context")
            if context is not None and (
                not isinstance(context, dict)
                or not isinstance(context.get("document_id"), str)
                or not isinstance(context.get("section"), str)
                or len(context["document_id"]) > 100
                or len(context["section"]) > 200
            ):
                self._send(400, {"error": {"code": "invalid_context", "message": "context must contain a document_id and section."}, "request_id": request_id})
                return
            result = chat(
                message,
                context_document_id=context.get("document_id") if context else None,
                context_section=context.get("section") if context else None,
            )
            status = 400 if "error" in result else 200
            elapsed_ms = (time.perf_counter() - started) * 1000
            with LOCK:
                METRICS["chat_requests"] += 1
                METRICS["handoffs"] += int(bool(result.get("handoff", False)))
                METRICS["errors"] += int(status >= 400)
                METRICS["latencies_ms"].append(elapsed_ms)
                del METRICS["latencies_ms"][:-5000]
            LOG.info("request_id=%s route=chat elapsed_ms=%.1f handoff=%s", result["request_id"], elapsed_ms, result.get("handoff", False))
            self._send(status, result)
        else:
            self._send(404, {"error": {"code": "not_found", "message": "Route not found."}, "request_id": request_id})


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
    host, port = os.environ.get("ASSISTANT_HOST", "127.0.0.1"), int(os.environ.get("ASSISTANT_PORT", "8000"))
    server = ThreadingHTTPServer((host, port), Handler)
    LOG.info("starting host=%s port=%d", host, port)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        LOG.info("shutdown requested")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
