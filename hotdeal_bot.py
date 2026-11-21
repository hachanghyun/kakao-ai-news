"""
뽐뿌 핫딜 → 내 키워드만 골라 → 카톡

실행: python hotdeal_bot.py          (실제 발송)
      python hotdeal_bot.py --dry    (발송 없이 결과만 출력)
      python hotdeal_bot.py --all    (처음 한 번: 이미 지난 글은 보낸 걸로 표시만 하고 끝냄)
"""
import os
import re
import sys

import feedparser

import kakao
from ai import ask_json

# ===================== 여기만 바꾸면 됩니다 =====================
FEEDS = [
    "https://www.ppomppu.co.kr/rss.php?id=ppomppu",    # 뽐뿌게시판 (국내 핫딜)
    # "https://www.ppomppu.co.kr/rss.php?id=ppomppu4", # 해외뽐뿌 (주소는 사이트에서 확인)
]
KEYWORDS = ["무신사"]#["에어팟", "버즈", "다이슨"]      # 제목에 하나라도 있으면 알림
EXCLUDE = []#["중고", "케이스", "종료"]          # 이 단어가 있으면 제외
MAX_PRICE = 0                                # 이 가격 이하만 (0 = 가격 상관없음)

# AI 모드 (선택): 키워드 대신 "관심 분야"를 말로 적으면 AI가 판단
#   예) AI_INTEREST = "캠핑용품, 아기 기저귀·분유"
#   비워두면 AI를 안 씀 → OpenAI 키 없이 완전 무료
AI_INTEREST = ""
# ================================================================

SENT_FILE = os.path.join(kakao.BASE, "sent_deals.json")


def parse_price(title: str) -> int | None:
    """제목에서 가격 숫자 뽑기. 예) '(229,000/무료)' → 229000, '39만원' → 390000"""
    man = re.search(r"(\d+(?:\.\d+)?)\s*만\s*원", title)
    if man:
        return int(float(man.group(1)) * 10000)
    for m in re.findall(r"(\d{1,3}(?:,\d{3})+|\d{4,})\s*원?", title):
        n = int(m.replace(",", ""))
        if n >= 100:
            return n
    return None


def collect() -> list[dict]:
    sent = set(kakao.load_json(SENT_FILE, []))
    items = []
    for url in FEEDS:
        feed = feedparser.parse(url)
        for e in feed.entries[:50]:
            link, title = e.get("link"), (e.get("title") or "").strip()
            if link and link not in sent:
                items.append({"title": title, "link": link, "price": parse_price(title)})
    print(f"📥 새 글 {len(items)}건")
    return items


def keyword_filter(items: list[dict]) -> list[dict]:
    out = []
    for i in items:
        t = i["title"].lower()
        if any(x.lower() in t for x in EXCLUDE):
            continue
        if MAX_PRICE and i["price"] and i["price"] > MAX_PRICE:
            continue
        if any(k.lower() in t for k in KEYWORDS):
            out.append(i)
    return out


AI_SYSTEM = """당신은 핫딜 알림 비서입니다. 사용자의 관심 분야: {interest}
주어진 핫딜 글 목록에서 관심 분야에 해당하는 것만 고르세요.
- title: 상품명과 가격을 짧게 (30자 이내)
- desc: 한 줄 평 (25자 이내, 예: "역대 최저가급", "흔한 할인가")
- link: 그대로
관심 분야와 무관하면 제외. 출력은 JSON 배열만: [{{"title": "...", "desc": "...", "link": "..."}}]"""


def ai_filter(items: list[dict]) -> list[dict]:
    listing = "\n".join(f"- {i['title']} | {i['link']}" for i in items[:50])
    picked = ask_json(AI_SYSTEM.format(interest=AI_INTEREST), listing)
    if isinstance(picked, list):
        return picked
    print("⚠️ AI 판단 실패 → 키워드 방식으로 대체")
    return keyword_filter(items)


def main():
    dry, first = "--dry" in sys.argv, "--all" in sys.argv
    items = collect()
    if first:
        kakao.save_json(SENT_FILE, [i["link"] for i in items])
        print("✅ 지금까지 글은 보낸 걸로 표시했습니다. 다음부터 새 글만 알림.")
        return
    if not items:
        print("새 글 없음.")
        return
    deals = ai_filter(items) if AI_INTEREST else keyword_filter(items)
    for d in deals:
        d.setdefault("desc", f"{d['price']:,}원" if d.get("price") else "뽐뿌 핫딜")
        print(f" • {d['title']} — {d['desc']}\n   {d['link']}")
    if not deals:
        print("조건에 맞는 핫딜 없음.")
    elif dry:
        print("(--dry: 발송 생략)")
    else:
        kakao.send_items("🔥 핫딜 알림", deals)
    if not dry:
        sent = kakao.load_json(SENT_FILE, [])
        kakao.save_json(SENT_FILE, (sent + [i["link"] for i in items])[-3000:])


if __name__ == "__main__":
    main()
