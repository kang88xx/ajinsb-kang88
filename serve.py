"""vercel.json의 rewrites·redirects를 흉내 내어 public 폴더를 로컬에서 연다. 시험용.

실행: python 06_기존사이트_운영/serve.py [포트]   (기본 8770)
"""
import json
import mimetypes
import re
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qsl, unquote, urlsplit

HERE = Path(__file__).resolve().parent
PUBLIC = HERE / "public"
CONFIG = json.loads((HERE / "vercel.json").read_text(encoding="utf-8"))


def matches(rule, path, query):
    if rule["source"] != path:
        return False
    for cond in rule.get("has", []):
        value = query.get(cond["key"])
        if value is None or ("value" in cond and not re.fullmatch(cond["value"], value)):
            return False
    return True


class Site(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        req = urlsplit(self.path)
        path, query = unquote(req.path), dict(parse_qsl(req.query, keep_blank_values=True))
        for rule in CONFIG.get("redirects", []):
            if matches(rule, path, query):
                self.send_response(307)
                self.send_header("Location", rule["destination"])
                self.end_headers()
                return
        if path.startswith("/_vercel/insights/"):  # Vercel에서만 응답하는 방문 집계 스크립트
            self.send_response(200); self.send_header("Content-Type", "text/javascript"); self.send_header("Content-Length", "0"); self.end_headers()
            return
        target = PUBLIC / path.lstrip("/")
        if path.endswith("/"):
            target = target / "index.html"
        if not target.is_file():  # 실제 파일이 rewrites보다 먼저다 (Vercel과 같은 순서)
            for rule in CONFIG.get("rewrites", []):
                if matches(rule, path, query):
                    target = PUBLIC / rule["destination"].lstrip("/")
                    break
        status = 200
        if not target.is_file() or PUBLIC not in target.resolve().parents:
            target, status = PUBLIC / "404.html", 404
        body = target.read_bytes()
        mime = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
        if path == "/_external/fonts.googleapis.com/css":
            mime = "text/css"
        if mime.startswith("text/") or "javascript" in mime:
            mime += "; charset=utf-8"
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8770
    print(f"http://127.0.0.1:{port}/", flush=True)
    ThreadingHTTPServer(("127.0.0.1", port), Site).serve_forever()
