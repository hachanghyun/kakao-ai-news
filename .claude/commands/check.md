---
description: 환경 점검 — 가상환경, 패키지, .env 키, 카카오 토큰 권한, 두 봇 --dry
---
아래를 순서대로 점검하고 결과를 ✅/❌ 표로 보여줘. 비밀값은 절대 출력하지 말고 "있음/없음"만.

1. 지금 쓰는 python이 .venv 안의 것인지
2. requirements.txt 패키지 설치 여부 (없으면 설치)
3. .env에 KAKAO_REST_KEY, KAKAO_CLIENT_SECRET, OPENAI_API_KEY가 비어 있지 않은지
4. tokens.json 존재 여부, 그 안의 "scope"에 talk_message가 있는지
5. `python hotdeal_bot.py --dry`, `python news_bot.py --dry` 실행 결과 요약

❌ 항목마다 CLAUDE.md의 "자주 나는 오류" 기준으로 사용자가 할 일을 한 줄씩 적어줘.
