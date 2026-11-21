"""
매일 아침 AI 뉴스 → 카테고리별로 AI가 골라 요약 → 카톡

실행: python news_bot.py          (실제 발송)
      python news_bot.py --dry    (발송 없이 결과만 출력)
"""
import os
import sys
from datetime import datetime, timedelta, timezone

import feedparser

import kakao
from ai import ask_json

# ===================== 여기만 바꾸면 됩니다 =====================
FEEDS = [
    "https://www.aitimes.com/rss/allArticle.xml",
    "https://techcrunch.com/category/artificial-intelligence/feed/",
    "https://www.theverge.com/rss/ai-artificial-intelligence/index.xml",
    "https://venturebeat.com/category/ai/feed/",
    "https://www.technologyreview.com/topic/artificial-intelligence/feed",
]
HOURS = 24   # 최근 몇 시간 기사만

# 카테고리별로 1개씩 (카톡 카드 한 장에 3칸 → 최대 3개 권장)
CATEGORIES = [
    ("모델·빅테크", "OpenAI·구글·Anthropic·메타 등의 새 모델, 제품 출시, 대형 발표"),
    ("국내", "한국 기업·정부·서비스의 AI 소식"),
    ("써볼 만한 툴", "일반인이 오늘 바로 써볼 수 있는 AI 서비스·기능·업데이트"),
]
# ================================================================

SENT_FILE = os.path.join(kakao.BASE, "sent_news.json")
KST = timezone(timedelta(hours=9))

SYSTEM = """당신은 AI 업계 뉴스 큐레이터입니다.
주어진 기사 목록에서 아래 카테고리마다 가장 중요한 뉴스를 1개씩 골라 한국어로 정리합니다.

카테고리:
{categories}

규칙:
- 카테고리 순서대로, 카테고리마다 정확히 1개. 같은 사건은 한 번만.
- 해당 카테고리에 맞는 기사가 없으면 그 카테고리는 건너뜀.
- title: 한국어 20자 이내, 핵심만. 띄어쓰기는 평소처럼.
- desc: 기사 핵심을 한국어 2~3문장, 120자 이내로 요약. 무슨 일인지 + 왜 중요한지.
- link: 원문 링크 그대로.
- 원문에 없는 내용 추가 금지. 투자 권유 표현 금지.
- 출력은 JSON 배열만: [{{"category": "카테고리 이름", "title": "...", "desc": "...", "link": "..."}}]"""


def collect() -> list[dict]:
    sent = set(kakao.load_json(SENT_FILE, []))
    cutoff = datetime.now(timezone.utc) - timedelta(hours=HOURS)
    items, seen = [], set()
    for url in FEEDS:
        feed = feedparser.parse(url)
        for e in feed.entries[:30]:
            link = e.get("link")
            if not link or link in sent or link in seen:
                continue
            t = e.get("published_parsed") or e.get("updated_parsed")
            if t and datetime(*t[:6], tzinfo=timezone.utc) < cutoff:
                continue
            seen.add(link)
            items.append({"title": e.get("title", "").strip(), "link": link,
                          "summary": (e.get("summary") or "").replace("\n", " ")[:500],
                          "source": feed.feed.get("title", "")})
    print(f"📥 수집 {len(items)}건")
    return items


def pick(items: list[dict]) -> list[dict]:
    if not items:
        return []
    listing = "\n".join(f"- [{i['source']}] {i['title']} | {i['summary'][:400]} | {i['link']}"
                        for i in items[:40])
    cats = "\n".join(f"- {c}: {d}" for c, d in CATEGORIES)
    picked = ask_json(SYSTEM.format(categories=cats), listing)
    if isinstance(picked, list) and picked:
        for p in picked:
            if p.get("category"):
                p["title"] = f"[{p['category']}] {p['title']}"
        print(f"🤖 AI 선택 {len(picked)}건")
        return picked[:len(CATEGORIES)]
    # AI 없을 때: 최신 기사 제목 그대로
    return [{"title": i["title"][:30], "desc": i["source"][:40], "link": i["link"]}
            for i in items[:3]]


def main():
    dry = "--dry" in sys.argv
    items = collect()
    news = pick(items)
    if not news:
        print("새 뉴스 없음. 발송 안 함.")
        return
    for n in news:
        print(f" • {n['title']} — {n.get('desc', '')}\n   {n['link']}")
    if dry:
        print("(--dry: 발송 생략)")
        return
    header = f"🤖 오늘의 AI 뉴스 {datetime.now(KST):%m/%d}"
    for n in news:  # 기사마다 한 개씩: 제목 + 요약 + 기사 보기 버튼
        kakao.send(kakao.text_template(f"{header}\n\n{n['title']}\n\n{n.get('desc', '')}",
                                       n["link"], "기사 보기"))
    sent = kakao.load_json(SENT_FILE, [])
    kakao.save_json(SENT_FILE, (sent + [i["link"] for i in items])[-2000:])


if __name__ == "__main__":
    main()
