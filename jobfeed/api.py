"""Small dependency-free HTTP API for the job feed."""
import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from .feed import load, search

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "jobs.json"
PAGE_FILE = Path(__file__).resolve().parent.parent / "frontend" / "index.html"


class JobsHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        request = urlsplit(self.path)
        if request.path == "/":
            body = PAGE_FILE.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        if request.path != "/jobs":
            self.send_error(404, "Not found")
            return

        params = parse_qs(request.query)
        city = params.get("city", [None])[0]
        role = params.get("q", [None])[0]
        jobs = search(load(DATA_FILE), city=city, role_contains=role)
        body = json.dumps(jobs, ensure_ascii=False).encode("utf-8")

        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main():
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", "8000"))
    server = HTTPServer((host, port), JobsHandler)
    browser_host = "127.0.0.1" if host in ("0.0.0.0", "::") else host
    print(f"Server running. Open http://{browser_host}:{port}/")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
