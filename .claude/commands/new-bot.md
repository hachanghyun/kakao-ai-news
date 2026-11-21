---
description: 새 알림 봇 만들기 — /new-bot 정부 지원사업 공고 알림 (매일 9시)
---
요청: $ARGUMENTS

hotdeal_bot.py와 news_bot.py 구조를 따라 새 봇 파일을 만들어줘.
- 데이터는 공식 RSS 또는 공식 공개 API만. 쓸 수 있는 소스가 없거나 API 키 발급이 필요하면 먼저 알려주고 진행 여부를 물어봐
- 설정 블록(소스, 키워드/카테고리)은 파일 위쪽에 "# 여기만 바꾸면 됩니다"로
- 발송은 kakao.send_items, AI가 필요하면 ai.ask_json (키 없을 때도 동작하게)
- 이미 보낸 기록 파일 sent_<이름>.json 생성 (내용 [])
- --dry 옵션 지원
- .github/workflows/<이름>.yml 추가 (기존 yml 형식, cron은 UTC로 변환해서 주석에 한국시간 표기)
- 완성 후 --dry 실행 결과와, 카카오 웹 도메인 등록이 필요한 주소, 필요한 GitHub Secrets를 정리해줘
