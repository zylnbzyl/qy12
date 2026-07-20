"""
一次性访问链接生成器后端
- GET  /              → 生成器页面
- POST /api/generate  → 生成一次性 token，返回链接
- GET  /go/<token>    → 校验 token：未用→标记已用+302跳转下载页；已用/不存在→过期页
- GET  /api/stats     → 统计数据
- GET  /api/recent    → 最近生成的链接列表
Token 持久化到 tokens.json
"""
import http.server
import json
import os
import threading
import time
import secrets
from urllib.parse import urlparse

PORT = int(os.environ.get("PORT", 9000))
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INDEX_PATH = os.path.join(BASE_DIR, "index.html")
EXPIRED_PATH = os.path.join(BASE_DIR, "expired.html")
TOKEN_FILE = os.path.join(BASE_DIR, "tokens.json")
TARGET_URL = "https://ce2fca08d746411ba65b6fe9cd8c8d32.app.codebuddy.work/"

_lock = threading.Lock()


def load_tokens():
    if os.path.exists(TOKEN_FILE):
        try:
            with open(TOKEN_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}


def save_tokens(tokens):
    with open(TOKEN_FILE, "w", encoding="utf-8") as f:
        json.dump(tokens, f, ensure_ascii=False, indent=2)


def get_client_ip(handler):
    cf = handler.headers.get("CF-Connecting-IP")
    if cf:
        return cf.strip()
    xf = handler.headers.get("X-Forwarded-For")
    if xf:
        return xf.split(",")[0].strip()
    return handler.client_address[0]


class Handler(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def _html(self, path, code=200):
        try:
            with open(path, "r", encoding="utf-8") as f:
                body = f.read().encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)
        except Exception:
            self.send_error(500)

    def _json(self, data, code=200):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _redirect(self, url):
        self.send_response(302)
        self.send_header("Location", url)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_GET(self):
        p = urlparse(self.path).path

        if p in ("/", "/index.html"):
            self._html(INDEX_PATH)
            return

        if p == "/api/stats":
            with _lock:
                t = load_tokens()
            total = len(t)
            used = sum(1 for v in t.values() if v.get("used"))
            self._json({"total": total, "used": used, "unused": total - used})
            return

        if p == "/api/recent":
            with _lock:
                t = load_tokens()
            items = sorted(t.items(), key=lambda x: x[1].get("created", 0), reverse=True)[:12]
            out = []
            for k, v in items:
                out.append({
                    "id": k[:8],
                    "full_token": k,
                    "created": v.get("created"),
                    "used": v.get("used", False),
                    "used_at": v.get("used_at"),
                    "used_ip": v.get("used_ip"),
                })
            self._json(out)
            return

        if p.startswith("/go/"):
            token = p[4:].strip("/")
            if not token:
                self._html(EXPIRED_PATH, 404)
                return
            ip = get_client_ip(self)
            with _lock:
                t = load_tokens()
                if token not in t:
                    self._html(EXPIRED_PATH, 404)
                    return
                rec = t[token]
                if rec.get("used"):
                    # 已被访问过：同 IP 放行（隧道重试/用户重开），不同 IP 拦截
                    if rec.get("used_ip") != ip:
                        self._html(EXPIRED_PATH, 410)
                        return
                    # 同 IP，放行跳转
                else:
                    # 首次访问
                    rec["used"] = True
                    rec["used_at"] = time.time()
                    rec["used_ip"] = ip
                    save_tokens(t)
            self._redirect(TARGET_URL)
            return

        # 静态文件兜底
        safe = p.lstrip("/")
        if ".." not in safe and "/" not in safe:
            fp = os.path.join(BASE_DIR, safe)
            if os.path.isfile(fp):
                with open(fp, "rb") as f:
                    data = f.read()
                self.send_response(200)
                self.send_header("Content-Type", "application/octet-stream")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
                return

        self.send_error(404)

    def do_POST(self):
        p = urlparse(self.path).path
        if p == "/api/generate":
            token = secrets.token_urlsafe(16)
            now = time.time()
            with _lock:
                t = load_tokens()
                t[token] = {
                    "created": now,
                    "used": False,
                    "used_at": None,
                    "used_ip": None,
                }
                save_tokens(t)
            self._json({"token": token, "link": "/go/" + token, "created": now})
            return
        if p == "/api/clear":
            with _lock:
                save_tokens({})
            self._json({"ok": True})
            return
        self.send_error(404)


def main():
    srv = http.server.ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    print(f"One-Time Link Generator on :{PORT}")
    print(f"Target: {TARGET_URL}")
    srv.serve_forever()


if __name__ == "__main__":
    main()
