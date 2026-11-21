# 특가, 뉴스 알려주는 카톡 AI 비서

- **핫딜 봇** `hotdeal_bot.py` — 뽐뿌 새 글 중 내 키워드만 골라 30분마다 카톡 (AI 없이도 동작, 완전 무료)
- **뉴스 봇** `news_bot.py` — AI 뉴스 5곳 수집 → OpenAI가 카테고리별 1개씩 골라 한국어 요약 → 매일 아침 카톡

카톡 "나와의 채팅"으로 옵니다. 길게 눌러 **전달**하면 단톡방에도 공유할 수 있습니다.

```
kakao-ai-news/
├── hotdeal_bot.py     핫딜 봇 (위쪽 KEYWORDS만 바꾸면 됨)
├── news_bot.py        뉴스 봇 (위쪽 CATEGORIES만 바꾸면 됨)
├── kakao.py           카톡 발송·토큰 갱신 (건드릴 필요 없음)
├── ai.py              OpenAI 호출 (건드릴 필요 없음)
├── get_token.py       최초 1회: 카카오 로그인 → tokens.json
├── .env.example       키 넣는 양식 → 복사해서 .env
├── CLAUDE.md          Claude Code용 프로젝트 안내서
├── .claude/commands/  Claude Code 명령어 (/check, /keyword …)
└── .github/workflows/ 서버 자동 실행 설정 (뉴스: 매일 07:40 / 핫딜: 30분마다)
```

---

## 0. 설치 (수업 전에 해오기)

| 설치 | 주소 | 주의 |
|---|---|---|
| Python 3.12 | python.org/downloads | 윈도우: 설치 첫 화면 **"Add python.exe to PATH" 체크** |
| PyCharm Community (무료) 또는 VS Code | jetbrains.com/pycharm · code.visualstudio.com | 둘 중 하나 |
| GitHub 가입 | github.com | |
| 카카오 개발자 가입 | developers.kakao.com | 카카오 계정으로 로그인 |
| OpenAI API 키 (뉴스 봇용) | platform.openai.com | 결제수단 등록 + 크레딧 충전 필요. 사용량 한도 꼭 설정 |

확인: 터미널(맥) / PowerShell(윈도우)에서 `python --version` → `Python 3.12.x` 나오면 OK (맥은 `python3 --version`)

## 1. 코드 받기

1. 강사가 준 GitHub 템플릿 레포 → **Use this template → Create a new repository** → 이름 `kakao-bot`, **Private** 선택
2. 내 레포에서 **Code → Download ZIP** → 압축 풀기
3. PyCharm: **Open** → 압축 푼 폴더 / VS Code: **File → Open Folder**

## 2. 가상환경(venv) 만들기

**PyCharm** (추천)
1. Settings(맥 `⌘,` / 윈도우 `Ctrl+Alt+S`) → **Project → Python Interpreter**
2. **Add Interpreter → Add Local Interpreter → Virtualenv → New**, 위치 `.venv` → OK
3. 아래 Terminal 탭에서 `pip install -r requirements.txt`

**VS Code / 터미널**
```bash
python3 -m venv .venv
source .venv/bin/activate        # 윈도우: .venv\Scripts\activate
pip install -r requirements.txt
```
윈도우에서 activate가 빨간 글씨로 막히면 PowerShell에 한 번만:
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

## 3. 키 넣기

`.env.example`을 복사해서 이름을 `.env`로 바꾸고 채웁니다.
- `KAKAO_REST_KEY`, `KAKAO_CLIENT_SECRET` — 4번에서 받음
- `OPENAI_API_KEY` — OpenAI 대시보드 → API keys → Create (핫딜 봇만 쓸 거면 비워도 됨)

`.env`는 **절대 GitHub에 올리지 않습니다.** `.gitignore`에 이미 들어 있습니다.

## 4. 카카오 앱 설정 (최초 1회, 2025년 12월 개편 콘솔 기준)

주소: https://developers.kakao.com/console/app

**4-1. 앱 만들기**
- **애플리케이션 추가하기** → 앱 이름(아무거나) · 회사명(개인은 본인 이름) · 카테고리(아무거나) 입력
- 앱 대표 도메인은 비워두고 저장

**4-2. REST API 키 + 클라이언트 시크릿 복사**
- 만든 앱 클릭 → 왼쪽 **앱 → 플랫폼 키** → **REST API 키** 항목 클릭(상세 화면)
- **REST API 키** 값 → `.env`의 `KAKAO_REST_KEY`
- 같은 상세 화면의 **클라이언트 시크릿** 값 → `.env`의 `KAKAO_CLIENT_SECRET`
  (새로 만든 키는 시크릿이 기본으로 켜져 있어서, 안 넣으면 토큰 받을 때 오류)
- JavaScript 키, 네이티브 앱 키, **어드민 키는 쓰지 않음** (어드민 키는 절대 복사·공유 금지)

**4-3. 리다이렉트 URI 등록** (개편 후 REST API 키 아래로 이동)
- 4-2의 **REST API 키 상세 화면**에서 **카카오 로그인 리다이렉트 URI** → 등록
  ```
  http://localhost:8080/oauth
  ```
- 한 글자라도 다르면(끝에 `/` 추가 등) KOE006 오류

**4-4. 카카오 로그인 켜기**
- 왼쪽 **카카오 로그인 → 일반** → 사용 설정 **ON**

**4-5. 메시지 전송 권한**
- 왼쪽 **카카오 로그인 → 동의항목** → **접근권한** 영역의 **카카오톡 메시지 전송** → 설정
- **선택 동의** 선택, 동의 목적 칸이 있으면 `내 카카오톡으로 알림 받기` 입력 → 저장

**4-6. 메시지 링크용 웹 도메인 등록**
- 왼쪽 **앱 → 제품 링크 관리** → **웹 도메인** 에 아래를 한 줄씩 등록
  (카톡 메시지의 링크는 여기 등록된 사이트만 열림)
  ```
  https://www.ppomppu.co.kr
  http://www.ppomppu.co.kr
  https://www.aitimes.com
  https://techcrunch.com
  https://www.theverge.com
  https://venturebeat.com
  https://www.technologyreview.com
  ```

메뉴 이름이 조금 다르게 보이면: 리다이렉트 URI와 시크릿은 **REST API 키 상세 화면**, 링크 도메인은 **제품 링크 관리**에 있다는 것만 기억하면 됩니다.

## 5. 토큰 받기 = 내 컴퓨터에 서버 띄우기

```bash
python get_token.py
```
- 내 컴퓨터 **8080번 포트**에 작은 웹서버가 뜹니다
- 브라우저가 열리면 카카오 로그인 → 동의 → 카카오가 `http://localhost:8080/oauth?code=...` 로 돌려보냄
- 서버가 그 code로 토큰을 받아 `tokens.json`에 저장 → "완료!" 뜨면 끝

PyCharm에서는 `get_token.py` 우클릭 → **Run**

## 6. 뽐뿌 핫딜 봇 (`hotdeal_bot.py`)

뽐뿌게시판 새 글 중 **내 키워드가 제목에 있는 것만** 골라 카톡으로 보냅니다. OpenAI 키 없이 동작합니다.

**6-1. 내 키워드 넣기** — `hotdeal_bot.py` 위쪽 "여기만 바꾸면 됩니다" 부분
```python
KEYWORDS = ["에어팟", "버즈", "다이슨"]   # 제목에 하나라도 있으면 알림
EXCLUDE = ["중고", "케이스", "종료"]       # 이 단어가 있으면 제외
MAX_PRICE = 0                             # 이 가격 이하만 (0 = 상관없음). 예: 300000
```
- 대소문자 구분 없음. 띄어쓰기는 제목 그대로 맞춰야 함 (`에어팟 프로`보다 `에어팟`이 잘 걸림)
- 가격은 제목의 `(229,000/무료)`, `39만원` 같은 표기에서 자동으로 읽음. 못 읽으면 가격 조건 없이 통과

**6-2. 처음 한 번: 지난 글 건너뛰기**
```bash
python hotdeal_bot.py --all
```
지금 게시판에 있는 글을 "이미 본 글"로 표시만 하고 끝납니다. 안 하면 첫 실행에 예전 글이 한꺼번에 올 수 있습니다.

**6-3. 실행 (카톡 발송)**
```bash
python hotdeal_bot.py
```
- 새 글 중 키워드에 맞는 글이 있을 때만 카톡이 옵니다
- `--all` 직후에는 새 글이 없어서 "조건에 맞는 핫딜 없음"이 정상입니다

**카톡 오는 것까지 바로 테스트하기**
1. `sent_deals.json` 내용을 `[]`로 바꾸기 (본 글 기록 초기화)
2. `KEYWORDS = [""]` 로 바꾸기 → 빈 글자는 **모든 글**에 걸림
   - `EXCLUDE`는 `[""]`가 아니라 `[]`로 비워야 함 (`[""]`는 모든 글을 제외해 버림)
3. `python hotdeal_bot.py` → 최근 글 15개가 카톡으로 옴
4. 끝나면 키워드를 원래대로 돌리고 `python hotdeal_bot.py --all`

**6-4. (선택) AI 모드**
```python
AI_INTEREST = "캠핑용품, 아기 기저귀·분유"
```
키워드를 일일이 안 적어도 AI가 관심 분야인지 판단하고 한줄평을 붙입니다. OpenAI 키 필요. 비워두면 키워드 방식.

**6-5. 다른 게시판 추가**
```python
FEEDS = [
    "https://www.ppomppu.co.kr/rss.php?id=ppomppu",     # 뽐뿌게시판
    # "https://www.ppomppu.co.kr/rss.php?id=ppomppu4",  # 해외뽐뿌
]
```
게시판 RSS 주소는 브라우저로 열었을 때 `<rss>`로 시작하는지 확인하고 넣으세요. 너무 자주(1~2분마다) 실행하지 말 것.

**확인 체크리스트**
- 카카오 4-6 **웹 도메인**에 `https://www.ppomppu.co.kr`, `http://www.ppomppu.co.kr` 등록 (안 하면 링크가 안 열림)
- 서버(GitHub)에서는 **30분마다, 한국시간 09~24시**에 자동 실행 (`.github/workflows/hotdeal.yml`)

## 7. AI 뉴스 봇 (`news_bot.py`)

```bash
python news_bot.py
```
- `🤖 AI 선택 3건`이 보이면 정상. `OPENAI_API_KEY 없음`이 보이면 `.env` 확인
- 위쪽 `CATEGORIES`의 이름·설명만 바꾸면 주제 변경 (예: `("수익화", "AI로 돈 버는 사례")`)
- `FEEDS`에 RSS를 추가하면 그 사이트 도메인도 카카오 4-6에 추가

## PyCharm 팁

**`--all` 넣고 실행하기**
상단 실행 버튼 옆 ▼ → **Edit Configurations** → `hotdeal_bot` → **Script parameters**에 `--all` → OK

**디버깅 (멈춰서 들여다보기)**
1. `hotdeal_bot.py`의 `keyword_filter` 안 `t = i["title"].lower()` 줄 번호 옆을 클릭 → 빨간 점(브레이크포인트)
2. 벌레 모양 **Debug** 버튼
3. 그 줄에서 멈추면 아래 Variables 창에서 `i`, `t` 값 확인
4. `F8`(한 줄씩 진행) · `F9`(다음 멈춤까지) — 어떤 글이 왜 걸러지는지 눈으로 확인

## Claude Code로 고치고 늘리기 (선택)

이 폴더에는 Claude Code용 안내서 `CLAUDE.md`와 명령어가 들어 있습니다. 폴더에서 `claude` 실행 후 아래처럼 입력하면 됩니다.

| 명령 | 하는 일 |
|---|---|
| `/check` | 가상환경·패키지·.env·카카오 토큰 권한 점검 + 두 봇 `--dry` 실행 |
| `/keyword 에어팟, 캠핑 의자 / 제외: 중고 / 30만원 이하` | 핫딜 키워드 바꾸고 바로 테스트 |
| `/add-feed 블로터 IT뉴스` | RSS 찾아서 확인 후 추가, 등록할 카카오 도메인 안내 |
| `/new-bot 정부 지원사업 공고 알림 (매일 9시)` | 같은 구조로 새 알림 봇 + 자동 실행 설정 생성 |
| `/fix (오류 메시지 붙여넣기)` | 오류 원인과 해결 순서 |
| `/deploy` | GitHub 배포 전 점검 (Secrets, 실행 주기, 무료 한도) |

설치: macOS `curl -fsSL https://claude.ai/install.sh | bash` · Windows PowerShell `irm https://claude.ai/install.ps1 | iex` (Claude 유료 요금제 필요)

## 8. 서버에 올리기 (GitHub Actions, 무료)

컴퓨터를 꺼도 GitHub 서버가 대신 실행합니다.

1. 내 GitHub 레포 → **Settings → Secrets and variables → Actions → New repository secret**

   | 이름 | 값 |
   |---|---|
   | `KAKAO_REST_KEY` | REST API 키 |
   | `KAKAO_CLIENT_SECRET` | 클라이언트 시크릿 |
   | `KAKAO_REFRESH_TOKEN` | `tokens.json` 안의 `refresh_token` 값 |
   | `OPENAI_API_KEY` | OpenAI 키 (뉴스 봇용) |

2. 바꾼 키워드 반영: 레포에서 `hotdeal_bot.py` 열기 → 연필 아이콘 → 수정 → **Commit changes**
3. **Actions** 탭 → 워크플로 사용 허용 → "핫딜 카톡" → **Run workflow** → 카톡 오면 성공
4. 이후 자동: 핫딜 30분마다(한국시간 09~24시), 뉴스 매일 07:40

- 시간 바꾸기: `.github/workflows/*.yml`의 `cron` (UTC 기준, 한국시간 −9시간)
- GitHub 예약 실행은 몇 분~수십 분 늦을 수 있음
- 약 2개월 뒤 실패 메일이 오면: `python get_token.py` 다시 → `KAKAO_REFRESH_TOKEN` 시크릿만 교체
  (선택) Fine-grained token(이 레포, Secrets 읽기·쓰기)을 `GH_PAT` 시크릿으로 넣으면 자동 교체

---

## 자주 생기는 문제

| 증상 | 해결 |
|---|---|
| `python`이 없다고 나옴 | 윈도우: Python 재설치하며 PATH 체크 / 맥: `python3` |
| `ModuleNotFoundError` | venv 안 켜짐 or `pip install -r requirements.txt` 안 함. PyCharm은 인터프리터가 `.venv`인지 확인 |
| `KOE006` | REST API 키 상세 화면의 리다이렉트 URI가 정확히 `http://localhost:8080/oauth`인지 |
| 토큰 발급 시 client_secret 관련 오류 | `.env`의 `KAKAO_CLIENT_SECRET` 입력 (4-2) |
| `KOE101` | REST API 키 오타 |
| `Address already in use` | 8080 포트를 다른 프로그램이 사용 중. 그 프로그램 끄기 |
| 발송 `-402` | talk_message 동의항목 안 켬 → 켜고 `get_token.py` 다시 |
| 카톡은 오는데 링크가 안 열림 | 4-6 제품 링크 관리 → 웹 도메인 등록 |
| `토큰 갱신 실패` | `python get_token.py` 다시 |
| `수집 0건` / `새 글 0건`이 계속 나옴 | 대부분 **SSL 인증서 문제** → 아래 [수집 0건 해결](#수집-0건-해결-ssl-인증서) |
| `zsh: unknown file attribute` | 명령 뒤의 `# 주석`까지 붙여넣어서 생김. 명령어만 입력 (예: `python hotdeal_bot.py`) |
| `AI 호출 실패` | OpenAI 크레딧 / 키 확인. 모델 오류면 `.env`의 `AI_MODEL`을 대시보드에 보이는 저렴한 모델로 |

### 수집 0건 해결 (SSL 인증서)

**원인**: 봇은 `https://` 주소로 RSS를 받습니다. Python은 접속할 때 "진짜 그 사이트가 맞는지"를 **인증서 목록**으로 확인하는데, 이 목록이 비어 있거나 백신·회사망이 연결을 가로채면 접속을 끊습니다. 봇은 받은 글이 없으니 오류 없이 `수집 0건`만 출력합니다. 코드 문제가 아닙니다.

**1) 원인 확인** (가상환경 켠 상태에서)
```bash
python -c "import feedparser; f=feedparser.parse('https://www.aitimes.com/rss/allArticle.xml'); print(len(f.entries), f.get('bozo_exception'))"
```
- `50 None`처럼 숫자가 나오면 정상 → SSL 문제 아님 (RSS 주소를 브라우저로 열어 `<rss>`로 시작하는지 확인)
- `0 ... CERTIFICATE_VERIFY_FAILED`가 나오면 아래 해결법 진행

**2) 맥 해결법**
python.org에서 받은 Python은 인증서 목록이 빈 채로 설치됩니다. 한 번만 실행하면 됩니다.
```bash
open /Applications/Python\ 3.*/Install\ Certificates.command
```
- 창이 뜨고 `update complete`가 나오면 끝 → 터미널을 새로 열고 1)을 다시 실행해 확인
- Finder → 응용 프로그램 → `Python 3.xx` 폴더 → `Install Certificates.command` 더블클릭해도 같음

**3) 윈도우 해결법**
윈도우 Python은 보통 문제가 없고, 대부분 **백신(V3, 알약 등)이나 회사·학교 네트워크**가 HTTPS를 검사하면서 생깁니다. PowerShell에서 가상환경을 켜고:
```powershell
pip install --upgrade certifi
pip install pip-system-certs
```
- `pip-system-certs`는 윈도우에 등록된 인증서(백신·회사 인증서 포함)를 Python도 쓰게 해 줍니다
- 1)을 다시 실행해 확인. 그래도 안 되면 백신의 "HTTPS/웹 검사" 기능을 잠깐 끄고 테스트

**해결한 뒤에는** 핫딜 봇을 처음부터 다시 맞춥니다 (0건 상태에서 `--all`을 했다면 아무 글도 표시되지 않았기 때문):
```bash
python hotdeal_bot.py --all
python news_bot.py
```

GitHub Actions(서버)에서는 이 문제가 생기지 않습니다. 내 컴퓨터에서만 해결하면 됩니다.

비용: 카카오·GitHub 무료 · 핫딜 봇은 AI 안 쓰면 0원 · 뉴스 봇 OpenAI 하루 1회 요약 기준 월 몇백 원
