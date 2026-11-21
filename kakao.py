"""카카오 '나에게 보내기' 공통 모듈 (토큰 읽기·자동 갱신·발송)"""
import json
import os
import subprocess

import requests
from dotenv import load_dotenv

load_dotenv()
BASE = os.path.dirname(os.path.abspath(__file__))
TOKENS_FILE = os.path.join(BASE, "tokens.json")

REST_KEY = os.getenv("KAKAO_REST_KEY")
CLIENT_SECRET = os.getenv("KAKAO_CLIENT_SECRET") or None


def load_json(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def _save_refresh_to_github(refresh_token: str) -> None:
    """GitHub Actions에서 새 refresh_token이 나오면 Secret에 자동 저장 (GH_PAT 있을 때만)."""
    if not os.getenv("GITHUB_ACTIONS"):
        return
    if not os.getenv("GH_TOKEN"):
        print("⚠️ 새 refresh_token 발급됨. GH_PAT 시크릿이 없어 자동 저장 못 함 → "
              "로컬에서 get_token.py 다시 실행 후 KAKAO_REFRESH_TOKEN 시크릿 교체")
        return
    r = subprocess.run(["gh", "secret", "set", "KAKAO_REFRESH_TOKEN", "--body", refresh_token],
                       capture_output=True, text=True)
    print("🔐 KAKAO_REFRESH_TOKEN 시크릿 갱신" if r.returncode == 0 else f"⚠️ 시크릿 갱신 실패: {r.stderr}")


def refresh_tokens(tokens: dict) -> dict:
    data = {"grant_type": "refresh_token", "client_id": REST_KEY,
            "refresh_token": tokens["refresh_token"]}
    if CLIENT_SECRET:
        data["client_secret"] = CLIENT_SECRET
    r = requests.post("https://kauth.kakao.com/oauth/token", data=data, timeout=10)
    if r.status_code != 200:
        raise SystemExit(f"❌ 토큰 갱신 실패 → python get_token.py 다시 실행하세요\n{r.text}")
    new = r.json()
    tokens["access_token"] = new["access_token"]
    if "refresh_token" in new:  # 만료가 가까우면 새 refresh_token이 같이 옴
        tokens["refresh_token"] = new["refresh_token"]
        _save_refresh_to_github(new["refresh_token"])
    save_json(TOKENS_FILE, tokens)
    print("🔄 카카오 토큰 갱신")
    return tokens


def load_tokens() -> dict:
    tokens = load_json(TOKENS_FILE, None)
    if tokens:
        return tokens
    env_refresh = os.getenv("KAKAO_REFRESH_TOKEN")  # GitHub Actions용
    if env_refresh:
        return refresh_tokens({"access_token": "", "refresh_token": env_refresh})
    raise SystemExit("❌ 카카오 토큰 없음 → python get_token.py 먼저 실행하세요")


def send(template: dict) -> None:
    """template_object 하나를 내 카톡 '나와의 채팅'으로 발송"""
    tokens = load_tokens()
    for attempt in range(2):
        r = requests.post(
            "https://kapi.kakao.com/v2/api/talk/memo/default/send",
            headers={"Authorization": f"Bearer {tokens['access_token']}"},
            data={"template_object": json.dumps(template, ensure_ascii=False)},
            timeout=10,
        )
        if r.status_code == 401 and attempt == 0:
            tokens = refresh_tokens(tokens)
            continue
        if r.status_code == 403 and '"code":-402' in r.text.replace(" ", ""):
            raise SystemExit(
                "❌ 카톡 발송 권한 없음 (talk_message 미동의)\n"
                "  1) 카카오 콘솔 > 카카오 로그인 > 동의항목 > 카카오톡 메시지 전송 = 선택 동의\n"
                "  2) tokens.json 삭제 후 python get_token.py 다시 실행, 동의 화면에서 메시지 전송 체크\n"
                "  3) 동의 화면이 안 뜨면 카카오톡 > 설정 > 카카오계정 > 연결된 서비스 관리에서 앱 연결 끊고 2) 반복")
        if r.status_code != 200:
            raise SystemExit(f"❌ 카톡 발송 실패 {r.status_code}: {r.text}")
        print("📨 카톡 발송 완료")
        return


def link(url: str) -> dict:
    return {"web_url": url, "mobile_web_url": url}


def text_template(text: str, url: str, button: str = "자세히 보기") -> dict:
    return {"object_type": "text", "text": text[:200], "link": link(url), "button_title": button}


def list_template(header: str, header_url: str, items: list[dict]) -> dict:
    """items: [{title, desc, link}] 2~3개"""
    return {
        "object_type": "list",
        "header_title": header[:200],
        "header_link": link(header_url),
        "contents": [{"title": i["title"], "description": i.get("desc", ""), "link": link(i["link"])}
                     for i in items[:3]],
    }


def send_items(header: str, items: list[dict]) -> None:
    """여러 개면 3개씩 리스트 카드로, 1개면 텍스트로 나눠 발송"""
    for start in range(0, len(items), 3):
        chunk = items[start:start + 3]
        if len(chunk) == 1:
            i = chunk[0]
            send(text_template(f"{header}\n\n{i['title']}\n{i.get('desc', '')}", i["link"]))
        else:
            send(list_template(header, chunk[0]["link"], chunk))
