---
description: GitHub 배포 점검 — Secrets, .gitignore, 워크플로 주기
---
GitHub Actions 배포 전 점검을 해줘. 코드 수정은 필요한 경우에만.

1. `git status`가 가능하면 .env, tokens.json이 추적되지 않는지 확인 (불가하면 .gitignore 내용 확인)
2. .github/workflows/*.yml의 cron을 한국시간으로 풀어서 표로 (예: */30 0-14 → 30분마다 09~24시)
3. 워크플로가 쓰는 Secret 이름 목록과, 각각 어디서 값을 가져오는지 (KAKAO_REFRESH_TOKEN은 tokens.json의 refresh_token)
4. GitHub 웹에서 할 일 순서: Settings > Secrets and variables > Actions 등록 → Actions 탭 활성화 → Run workflow
5. 한 달 예상 사용 시간(분)과 무료 한도(Private 2,000분) 비교
