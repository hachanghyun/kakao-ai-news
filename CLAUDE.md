# kakao-ai-news — 카카오톡 AI 비서 (핫딜 · 뉴스 알림)

사용자는 코딩 입문자다. 답변은 한국어로, 짧게, 다음에 할 행동 위주로 한다.

## 구조
| 파일 | 역할 | 수정 |
|---|---|---|
| `hotdeal_bot.py` | 뽐뿌 RSS → 키워드 필터 → 카톡 | 위쪽 `# 여기만 바꾸면 됩니다` 블록만 |
| `news_bot.py` | AI 뉴스 RSS → OpenAI가 카테고리별 선정·요약 → 카톡 | 위쪽 설정 블록, `SYSTEM` 프롬프트 |
| `kakao.py` | 카카오 토큰 로드·자동 갱신·발송 (`send`, `send_items`) | 이유 없이 수정 금지 |
| `ai.py` | OpenAI 호출 `ask_json`. 키 없거나 실패 시 `None` | 이유 없이 수정 금지 |
| `get_token.py` | localhost:8080 서버 → 카카오 로그인 → `tokens.json` | 포트 변경 시에만 |
| `.github/workflows/*.yml` | GitHub Actions 예약 실행 (cron은 UTC) | 실행 주기 변경 시 |
| `sent_news.json`, `sent_deals.json` | 이미 보낸 링크 기록 (중복 방지) | 테스트 시 `[]`로 초기화 가능 |

## 실행
- 가상환경: Windows `.venv\Scripts\activate` / macOS `source .venv/bin/activate`
- 설치: `pip install -r requirements.txt`
- 테스트는 항상 `--dry` 먼저: `python hotdeal_bot.py --dry`, `python news_bot.py --dry`
- 핫딜 최초 1회: `python hotdeal_bot.py --all` (기존 글을 본 것으로 표시)
- 토큰 재발급: `tokens.json` 삭제 후 `python get_token.py`

## 반드시 지킬 것
- `.env`, `tokens.json`의 **값을 출력·복사·커밋하지 않는다.** 존재 여부와 키 이름만 확인한다.
- 실제 카톡 발송(`--dry` 없는 실행)은 사용자가 요청했을 때만 한다.
- 새 봇은 `kakao.send_items(header, items)`와 `ai.ask_json(system, user)`를 재사용한다. items 형식: `[{"title", "desc", "link"}]`.
- RSS(공식 피드)와 공식 API만 사용한다. 웹페이지 크롤링·로그인 우회는 하지 않는다. 피드는 10~30분보다 자주 부르지 않는다.
- 카카오 템플릿 제한: 리스트 카드 2~3개, 텍스트 200자. `send_items`가 자동으로 나눠 보낸다.
- 새 RSS 사이트를 추가하면 **카카오 콘솔 > 앱 > 제품 링크 관리 > 웹 도메인**에 그 도메인 등록이 필요하다고 사용자에게 알린다.
- LLM은 판단이 필요한 곳(분류·요약)에만 쓴다. 키워드 비교 같은 건 코드로 한다.
- 라이브러리를 추가하면 `requirements.txt`에 반영한다.
- 비밀키가 필요한 새 설정은 `.env.example`과 워크플로 `env:`에 이름만 추가하고, GitHub Secrets 등록이 필요하다고 알린다.

## 카카오 콘솔 위치 (2025.12 개편 기준)
- REST API 키·클라이언트 시크릿·리다이렉트 URI: **앱 > 플랫폼 키 > REST API 키 상세**
- 카카오 로그인 ON: **카카오 로그인 > 일반**
- 메시지 권한: **카카오 로그인 > 동의항목 > 카카오톡 메시지 전송 = 선택 동의**
- 링크 도메인: **앱 > 제품 링크 관리 > 웹 도메인**

## 자주 나는 오류
| 증상 | 원인 → 조치 |
|---|---|
| `-402 insufficient scopes`, `allowed_scopes: []` | 메시지 동의 없이 받은 토큰 → 동의항목 확인 → `tokens.json` 삭제 → `get_token.py` 재실행, 동의 화면에서 메시지 전송 체크. 동의 화면이 안 뜨면 카카오톡 > 설정 > 카카오계정 > 연결된 서비스 관리에서 연결 끊기 |
| `KOE006` | REST API 키 상세의 리다이렉트 URI ≠ `http://localhost:8080/oauth` |
| 토큰 발급 시 client_secret 오류 | `.env`의 `KAKAO_CLIENT_SECRET` 누락 |
| `OPENAI_API_KEY 없음` / `AI 호출 실패` | `.env` 키 확인, 크레딧, `AI_MODEL` 모델명 |
| 링크가 안 열림 | 웹 도메인 미등록 |
| `Address already in use` | 8080 점유 프로세스 종료 |
| `ModuleNotFoundError` | 인터프리터가 `.venv`인지, `pip install -r requirements.txt` |
| Actions 실패 | Secret 이름 오타 (`KAKAO_REST_KEY`, `KAKAO_CLIENT_SECRET`, `KAKAO_REFRESH_TOKEN`, `OPENAI_API_KEY`) |
