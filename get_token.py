"""
최초 1회만 실행: 카카오 로그인 → 토큰 발급 → tokens.json 저장

실행: python get_token.py
브라우저가 열리면 카카오 로그인 + "메시지 전송" 동의 → 창에 "완료"가 뜨면 끝.
"""
import json
import os
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlencode, urlparse

import requests
from dotenv import load_dotenv

load_dotenv()
REST_KEY = os.getenv("KAKAO_REST_KEY")
CLIENT_SECRET = os.getenv("KAKAO_CLIENT_SECRET") or None
REDIRECT_URI = "http://localhost:8080/oauth"
TOKENS_FILE = "tokens.json"

if not REST_KEY:
    raise SystemExit(".env 에 KAKAO_REST_KEY 를 먼저 넣어주세요.")


def exchange_code(code: str) -> dict:
    data = {
        "grant_type": "authorization_code",
        "client_id": REST_KEY,
        "redirect_uri": REDIRECT_URI,
        "code": code,
    }
    if CLIENT_SECRET:
        data["client_secret"] = CLIENT_SECRET
    r = requests.post("https://kauth.kakao.com/oauth/token", data=data, timeout=10)
    r.raise_for_status()
    return r.json()


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlparse(self.path)
        if url.path != "/oauth":
            self.send_response(404)
            self.end_headers()
            return
        params = parse_qs(url.query)
        if "error" in params:
            msg = f"실패: {params.get('error_description', params['error'])[0]}"
        else:
            try:
                tokens = exchange_code(params["code"][0])
                with open(TOKENS_FILE, "w", encoding="utf-8") as f:
                    json.dump(tokens, f, ensure_ascii=False, indent=2)
                msg = "완료! tokens.json 저장됨. 이 창은 닫아도 됩니다."
                print("✅ 토큰 저장 완료 → tokens.json")
            except Exception as e:  # noqa: BLE001
                msg = f"토큰 발급 실패: {e}"
                print("❌", msg)
        body = f"<meta charset='utf-8'><h2>{msg}</h2>".encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(body)
        threading.Thread(target=self.server.shutdown, daemon=True).start()

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    auth_url = "https://kauth.kakao.com/oauth/authorize?" + urlencode({
        "client_id": REST_KEY,
        "redirect_uri": REDIRECT_URI,
        "response_type": "code",
        "scope": "talk_message",
    })
    print("브라우저에서 카카오 로그인을 진행하세요...")
    print("자동으로 안 열리면 이 주소를 복사해서 여세요:\n", auth_url)
    webbrowser.open(auth_url)
    HTTPServer(("localhost", 8080), Handler).serve_forever()
