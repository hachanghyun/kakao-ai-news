---
description: 핫딜 키워드 바꾸기 — /keyword 에어팟, 캠핑 의자 / 제외: 중고 / 30만원 이하
---
hotdeal_bot.py 위쪽 설정 블록만 수정해줘. 요청: $ARGUMENTS

- 포함 단어 → KEYWORDS, "제외" 뒤 단어 → EXCLUDE, "N만원 이하" → MAX_PRICE(원 단위 숫자)
- 다른 코드는 건드리지 말 것
- 수정 후 `python hotdeal_bot.py --dry` 실행해서 지금 걸리는 글이 있는지 보여줘. 없으면 "새 글이 올라오면 알림"이라고 설명
- GitHub에서도 같은 키워드를 쓰려면 저장소의 hotdeal_bot.py도 같은 내용으로 바꿔야 한다고 마지막에 알려줘
