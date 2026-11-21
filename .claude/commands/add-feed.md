---
description: RSS 추가 — /add-feed https://... 또는 /add-feed 블로터 IT뉴스
---
요청: $ARGUMENTS

1. 주소가 있으면 그 주소를, 사이트 이름만 있으면 그 사이트의 공식 RSS 주소를 찾아서 feedparser로 실제로 읽히는지 확인 (항목 수, 최신 글 제목 3개)
2. 읽히면 어느 봇에 맞는지 판단해서(뉴스 → news_bot.py, 핫딜 → hotdeal_bot.py) FEEDS에 추가
3. 읽히지 않거나 RSS가 없으면 추가하지 말고 이유를 설명. 크롤링으로 대체하지 말 것
4. 마지막에 "카카오 콘솔 > 앱 > 제품 링크 관리 > 웹 도메인에 등록할 주소"를 https/http 둘 다 적어줘
