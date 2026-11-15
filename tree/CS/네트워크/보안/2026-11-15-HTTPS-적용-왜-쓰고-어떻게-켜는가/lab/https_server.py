"""HTTPS 서버 + HTTP→HTTPS 리다이렉트 서버를 한 번에 띄운다.

사용법: python3 https_server.py   (lab 폴더에서, make_certs.sh 먼저 실행)
  - http://localhost:8080  → 301로 https://localhost:8443 으로 보낸다 (HTTP-01 챌린지 경로는 예외)
  - https://localhost:8443 → TLS로 응답하고 HSTS 헤더를 붙인다
"""
import http.server
import ssl
import threading
from pathlib import Path

HERE = Path(__file__).parent
HTTP_PORT, HTTPS_PORT = 8080, 8443


class RedirectHandler(http.server.SimpleHTTPRequestHandler):
    """평문 HTTP 서버. ACME HTTP-01 챌린지 파일만 그대로 주고, 나머지는 HTTPS로 보낸다."""

    def do_GET(self):
        if self.path.startswith("/.well-known/acme-challenge/"):
            return super().do_GET()  # CA가 토큰 파일을 가져가는 경로 (포트 80 역할)
        self.send_response(301)
        self.send_header("Location", f"https://localhost:{HTTPS_PORT}{self.path}")
        self.end_headers()

    do_HEAD = do_GET  # curl -I 같은 HEAD 요청도 똑같이 리다이렉트


class SecureHandler(http.server.SimpleHTTPRequestHandler):
    """HTTPS 서버. 응답마다 HSTS 헤더를 붙인다."""

    def end_headers(self):
        # TODO(직접 해보기): max-age를 0으로 바꾸면 브라우저/curl 동작이 어떻게 달라질지 생각해 보기
        self.send_header("Strict-Transport-Security", "max-age=31536000; includeSubDomains")
        super().end_headers()


def serve_http():
    http.server.ThreadingHTTPServer(("", HTTP_PORT), RedirectHandler).serve_forever()


def serve_https():
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.minimum_version = ssl.TLSVersion.TLSv1_2  # Mozilla Intermediate 프로필: 1.2 이상만
    ctx.load_cert_chain(certfile=HERE / "server.pem", keyfile=HERE / "server.key")
    srv = http.server.ThreadingHTTPServer(("", HTTPS_PORT), SecureHandler)
    srv.socket = ctx.wrap_socket(srv.socket, server_side=True)
    srv.serve_forever()


if __name__ == "__main__":
    threading.Thread(target=serve_http, daemon=True).start()
    print(f"HTTP  : http://localhost:{HTTP_PORT}  (→ HTTPS로 리다이렉트)")
    print(f"HTTPS : https://localhost:{HTTPS_PORT}")
    serve_https()
