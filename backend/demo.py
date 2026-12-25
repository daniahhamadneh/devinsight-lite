"""Starts the real API on a temporary database, sends requests, restarts it and records responses."""
import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

BACKEND = Path(__file__).resolve().parent
OUTPUT = BACKEND.parent / "docs" / "week03_sample_responses.txt"
URL = "http://127.0.0.1:8765"
lines = []


def start(env):
    server = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:app", "--port", "8765", "--log-level", "warning"],
        cwd=BACKEND, env=env)
    for _ in range(100):
        time.sleep(0.2)
        if server.poll() is not None:
            break
        try:
            urllib.request.urlopen(URL + "/openapi.json", timeout=1)
            return server
        except OSError:
            pass
    server.kill()
    raise SystemExit("The server did not start (is port 8765 busy?)")


def stop(server):
    server.terminate()
    server.wait()


def call(method, path, body=None):
    data = None if body is None else json.dumps(body).encode()
    request = urllib.request.Request(URL + path, data, {"Content-Type": "application/json"}, method=method)
    try:
        with urllib.request.urlopen(request) as response:
            status, text = response.status, response.read().decode()
    except urllib.error.HTTPError as error:
        status, text = error.code, error.read().decode()
    sent = "" if body is None else f" {json.dumps(body)}"
    lines.append(f"{method} {path}{sent}\n-> {status} {text}\n")


with tempfile.TemporaryDirectory() as folder:
    env = {**os.environ, "DATABASE_URL": f"sqlite:///{Path(folder, 'demo.db').as_posix()}"}
    server = start(env)
    try:
        call("POST", "/users", {"username": "rana", "role": "reporter"})
        call("POST", "/users", {"username": "sami", "role": "developer"})
        call("POST", "/issues", {"reporter_id": 1, "title": "Login button does not respond"})
        stop(server)
        lines.append("--- server restarted ---\n")
        server = start(env)
        call("GET", "/issues/1")
        call("GET", "/issues?q=login&status=open")
        call("PATCH", "/issues/1", {"priority": "high", "assignee_id": 2, "status": "in_progress"})
        call("POST", "/issues", {"reporter_id": 1, "title": "   "})
        call("POST", "/issues", {"reporter_id": 1, "title": "x", "status": "closed"})
        call("PATCH", "/issues/1", {"status": "open"})
        call("GET", "/issues/999")
        call("DELETE", "/issues/1")
        call("GET", "/issues/1")
    finally:
        stop(server)

OUTPUT.parent.mkdir(exist_ok=True)
OUTPUT.write_text("\n".join(lines), encoding="utf-8")
print("\n".join(lines))
