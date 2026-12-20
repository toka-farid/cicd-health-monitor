"""CI/CD Health Monitor - a small, dependency-free DevOps demo service.

Endpoints:
  GET  /health          liveness probe
  GET  /ready           readiness probe
  GET  /metrics         Prometheus-style plain-text metrics
  GET  /api/pipelines   sample pipeline runs with a heuristic risk score
  POST /api/evaluate    score a change: {files_changed, lines_changed,
                        author_experience_years, tests_passed, tests_total}
"""
import json
import os
import time
from http.server import BaseHTTPRequestHandler, HTTPServer

START = time.time()
REQUESTS = {"total": 0}

SAMPLE_PIPELINES = [
    {"name": "build-and-test", "branch": "main", "status": "success", "duration_s": 184},
    {"name": "docker-image", "branch": "main", "status": "success", "duration_s": 96},
    {"name": "deploy-staging", "branch": "develop", "status": "failed", "duration_s": 231},
]


def risk_score(files_changed, lines_changed, author_experience_years,
               tests_passed, tests_total):
    """Transparent heuristic (not an ML model): bigger churn and weaker
    test results raise the score; author experience lowers it."""
    score = 0.0
    score += min(files_changed, 50) * 0.6
    score += min(lines_changed, 2000) / 2000 * 30
    score -= min(author_experience_years, 10) * 2
    if tests_total:
        score += (1 - tests_passed / tests_total) * 40
    return max(0, min(100, round(score)))


def risk_level(score):
    return "low" if score < 30 else "medium" if score < 60 else "high"


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, content_type="application/json"):
        data = body.encode() if isinstance(body, str) else json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        REQUESTS["total"] += 1
        if self.path == "/health":
            self._send(200, {"status": "ok", "uptime_s": round(time.time() - START)})
        elif self.path == "/ready":
            self._send(200, {"status": "ready"})
        elif self.path == "/metrics":
            body = (f"# HELP http_requests_total Total HTTP requests\n"
                    f"# TYPE http_requests_total counter\n"
                    f"http_requests_total {REQUESTS['total']}\n"
                    f"# HELP uptime_seconds Process uptime\n"
                    f"# TYPE uptime_seconds gauge\n"
                    f"uptime_seconds {round(time.time() - START)}\n")
            self._send(200, body, "text/plain")
        elif self.path == "/api/pipelines":
            self._send(200, {"pipelines": SAMPLE_PIPELINES})
        else:
            self._send(404, {"error": "not found"})

    def do_POST(self):
        REQUESTS["total"] += 1
        if self.path != "/api/evaluate":
            return self._send(404, {"error": "not found"})
        try:
            length = int(self.headers.get("Content-Length", 0))
            payload = json.loads(self.rfile.read(length) or b"{}")
            score = risk_score(
                int(payload.get("files_changed", 0)),
                int(payload.get("lines_changed", 0)),
                float(payload.get("author_experience_years", 0)),
                int(payload.get("tests_passed", 0)),
                int(payload.get("tests_total", 0)),
            )
        except (ValueError, TypeError):
            return self._send(400, {"error": "invalid JSON payload"})
        self._send(200, {"risk_score": score, "risk_level": risk_level(score)})

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()
