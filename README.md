# 아이패드 미니 올인원 허브

아이패드 미니 1세대(iOS 8.4.1 사파리) 전용 **올인원 허브 웹앱**입니다.
`index.html` 파일 하나로 자체완결(외부 CDN·폰트·라이브러리 0, 100% ES5 JavaScript, iOS 8 호환 CSS)이라
GitHub Pages에서 그대로 열립니다.

- 접속 주소: https://pjh1769.github.io/ipad-mini-hub/
- 짧은 주소: **is.gd/L975gt** (예비: tinyurl.com/23498zc5)

## 탭 구성

### 🌙 시계 (야간 탁상 시계)
- 초대형 24시간/12시간 전환, 초 표시 ON/OFF, 한국어 날짜·요일
- 시계 숫자(시·분·초)와 날씨 기온은 **Helvetica Neue Bold(`font-weight:700`)** — iOS 8.4.1의 Helvetica Neue UltraLight(200)는 너무 얇아 보여 굵게 변경
- 야간 테마 4종: 앰버(기본) · 레드(수면용) · 그린 · 화이트 + **LCD 테마** (카시오 액정 느낌의 올리브 그린 바탕 + 진한 먹색) — 5번째 테마 버튼 `LCD`
- ⌚ **시계 모양: 기본 / 카시오** — 설정 바 둘째 줄 `시계 모양` 그룹(`기본` · `카시오`, 44px 버튼)에서 기본 디지털 시계 ↔ 레트로 카시오 전자시계(프레임리스 LCD) 모양을 고릅니다. `localStorage` 키 `ipadhub.v1.clockStyle` = `default` | `casio`(기본 `default`, 잘못된 저장값은 `default`로 보정해 되돌려 저장). 선택은 새로고침·전체화면·탭 이동 뒤에도 유지
  - 외부 웹폰트·CDN 0: 7세그먼트 숫자는 **인라인 SVG**(숫자당 `<polygon>` 세그먼트 7개 a~g)로 그리고, 꺼진 세그먼트는 낮은 opacity의 **고스트 세그먼트**(`88:88 88`)로 깔아 실제 LCD 질감을 냅니다
  - 상단 미니 바: 요일 `SUN`~`SAT` · `ALARM` 표시 · `24H`(12시간제면 `AM`/`PM`). 중앙: 큰 `HH:MM` + **깜빡이는 콜론**(초가 홀수면 꺼짐) + 작은 `SS`(초 표시 끔이면 숨김, 12시간제 오전 9시처럼 앞자리가 0이면 그 자리는 비움). 하단: `YYYY-MM-DD` 날짜 + 현재 날씨 아이콘·기온(같은 `#wxBox`/`#wxRow` 노드를 카시오 모드일 때 하단 줄로 옮겨 재사용), D-Day 칩은 시계 아래 그대로 유지
  - **프레임리스(무테)**: 바깥 베젤·테두리·그림자·액정 박스 배경·둥근 모서리·각인(`QUARTZ`·`DIGITAL`·`CHRONO`·`WR`·`LIGHT`)을 모두 없애고, 7세그먼트 숫자와 상단 표시·하단 날짜/날씨가 테마 화면 바탕색 위에 바로 놓입니다(2026-12-27 요청). 브랜드명·모델명 표기 없음
  - 테마 연동: 어두운 4종(앰버·레드·그린·화이트)은 검은 화면 바탕 + 테마 색 숫자, `LCD` 테마는 올리브 그린 화면 바탕(`#AEB98C`) + 진한 먹색 숫자(`#1A2110`)
  - 글자 크기 4단계(`작게`~`아주 크게`)와 **전체화면**(`#app.fsOn`)에서도 카시오 시계가 프레임 없이 그대로 유지되고 7세그먼트 높이·위아래 글자가 함께 조절됩니다. 번인 방지 5분 이동도 같은 `#clockShift` 안이라 함께 움직임
  - 1024×768 · 1024×672(사파리 주소창) · 768×1024 · 375×667에서 `아주 크게`까지 가로·세로 넘침 0 · 잘림 0. 좁은 화면(≤599px)에서는 설정 바 버튼 여백을 조금 줄여 5번째 테마까지 한 줄에 들어가게 함
- 화면 어둡게(Dim): 0% · 25% · 50% · 70% (하드웨어 최소 밝기보다 더 어둡게)
- D-Day 카운트다운: 추가·수정·삭제, 기본값 `연말정산 마감 (2026-12-31)`·`2027 새해 (2027-01-01)`
- 번인 방지: 5분마다 시계 위치를 몇 px씩 부드럽게 이동(기본 켬)
- 🖥 **전체화면** 버튼(시계 콘트롤 첫 줄) — 탭 바·설정 콘트롤·D-Day·미니 플레이어를 숨기고 시계 숫자(+현재 날씨)만 화면 가득 키움. 화면 아무 곳이나 탭하거나 우측 상단 `✕ 전체화면 해제`(또는 데스크톱 Esc)로 복귀. 라디오가 재생 중이면 소리는 그대로 이어짐(절대 끊지 않음)
  - 표준/벤더 Fullscreen API(`requestFullscreen`/`webkitRequestFullscreen`)를 지원하면 함께 호출, iOS 8.4.1 사파리처럼 미지원이면 앱 내 모드(`#app.fsOn`)만으로 동일하게 동작
  - 전체화면이 아닐 때 콘트롤 아래 한 줄 안내: `iPad 주소창 숨기기: 공유 → 홈 화면에 추가`
- 🌤 현재 날씨·기온 (날짜 아래 · D-Day 위, 시계와 같은 `#clockShift` 안이라 번인 방지 이동을 함께 함)
  - 큰 기온 숫자 + 인라인 SVG 날씨 아이콘(테마 색 `currentColor` 연동, 야간 테마 4종 모두 대응) + 보조 정보 한 줄: `호평동 · 맑음 · 체감 -18° · -15°/-4°`
  - **데이터 1순위(같은 출처 스냅샷)**: `weather.json` — GitHub Actions(`.github/workflows/weather.yml`)가 10분마다 Open-Meteo를 서버에서 받아 `gh-pages` 브랜치에 커밋하고, GitHub Pages와 **같은 출처·같은 인증서**로 내려받음. iOS 8.4.1 신뢰 저장소에 없는 Let's Encrypt ISRG Root X1/X2 문제를 우회
  - **2순위(직접 호출)**: Open-Meteo 무료 공개 API(`api.open-meteo.com/v1/forecast`, 키 불필요, CORS `*`)를 순수 ES5 `XMLHttpRequest`로 호출. 단 이 API는 ISRG Root X1/X2 체인이라 iOS 8.4.1 실기기에서는 인증서 오류(HTTP 0 / XHR) — 그래서 iOS 7~9 UA는 **스냅샷을 먼저** 시도하고, 다른 기기는 Open-Meteo 를 먼저 시도해 실패하면 스냅샷으로 넘어감
  - 위치: **호평동**(`37.6571, 127.2412`, 기본) ↔ **문래동**(`37.5179, 126.8967`) — 날씨 추가 표시를 탭하면 전환(토스트로 안내), 우측 ↻ 버튼은 즉시 재조회. 선택한 위치는 `localStorage` 키 `ipadhub.v1.wxLoc`에 저장
  - 갱신: 직접 API는 15분(TTL 900초), 스냅샷은 10분(TTL 600초)마다 재확인(1분마다 필요 여부 확인), 화면 복귀(`visibilitychange`·`pageshow`) 시에도 오래됐으면 갱신. 스냅샷은 90분을 넘기면 `오래된 정보`
  - WMO `weather_code` 대응 아이콘 11종: 맑음(낮 해/밤 달), 대체로 맑음·구름 조금(낮/밤), 흐림, 안개, 이슬비, 비, 눈, 소나기, 천둥번개
  - 오프라인·실패 대비: 마지막 성공 값을 `localStorage` 키 `ipadhub.v1.weather`에 저장(출처 `src: api|snap` 포함). 실패 시 캐시가 있으면 캐시 수치 + `오래된 정보 (HTTP 0 / XHR)` 같은 **원인 힌트**를 함께 표시하고, 캐시도 없으면 `--°` + `호평동 · 연결 실패 (HTTP 0 / XHR)`(또는 `HTTP 500`·`응답 시간 초과`·`응답 해석 실패 (JSON)`·`응답 형식 오류`)로 조용히 표시(에러 팝업 없음). 마지막 실패 원인은 `ipadhub.v1.wxLastErr`에 `{at, loc, api, snap}`로 남겨 실기기 진단에 씁니다.

### ⏱ 타이머 (집중 · 독서)
- 프리셋 `25분 집중` · `50분 딥워크` · `10분 휴식` · `5분 휴식`, 직접 입력 1~180분
- 초대형 남은 시간 + 가로 진행 막대, 시작 / 일시정지 / 초기화
- 완료 시 시각 플래시 배너 + Web Audio 알림음(첫 터치에서 오디오 unlock, 미지원 기기에서는 시각 알림만)
- 오늘 완료한 집중 세션 횟수(날짜가 바뀌면 자동 0으로 리셋)
- 타이머가 도는 중에 페이지를 새로 열어도 이어서 진행(종료 시각 기준)

### 🔗 도구
- 도구 탭의 모든 외부 링크(고정 카드·나만의 바로가기·바로 검색·유튜브 `단독 화면으로 열기`·최근 재생 `열기`·뉴스 제목)는 **새 창**(`target="_blank" rel="noopener noreferrer"`)으로 열립니다 — 허브 페이지는 그대로 유지됩니다.
- 🔍 바로 검색: 검색어 입력칸 + `네이버`·`구글`·`다음` 버튼(44px). 메인 화면을 건너뛰고 결과 페이지를 새 창으로 엽니다.
  - `네이버` → `https://m.search.naver.com/search.naver?query=<encodeURIComponent>`
  - `구글` → `https://www.google.com/search?q=<encodeURIComponent>`
  - `다음` → `https://m.search.daum.net/search?q=<encodeURIComponent>`
  - 버튼은 실제 `<a target="_blank" rel="noopener noreferrer">` 이고 `href`는 입력할 때마다 갱신. 빈 검색어는 `href`를 지우고 가벼운 안내 토스트만 표시.
  - `Enter`는 마지막으로 누른 엔진(기본 네이버)으로 검색. 선택은 `localStorage` 키 `ipadhub.v1.searchEngine`에 저장.
- 고정 카드: 📚 eBook 서재(https://pjh1769.github.io/ebook-library-reader/), 📝 공유 메모장(https://pjh1769.github.io/shared-memo/, 짧은 주소 `is.gd/yHnzPA`)
- ➕ 나만의 바로가기 추가·삭제(이름 + URL)
- ▶️ 유튜브 링크 바로 재생기
  - 유튜브 주소(`youtube.com/watch?v=…`, `youtu.be/…`, `m.youtube.com/…`, `youtube.com/shorts/…`, `youtube.com/embed/…`) 또는 11자리 영상 ID를 입력하면 영상 ID만 안전하게 추출합니다(유효하지 않으면 안내 표시, 링크 비활성).
  - `단독 화면으로 열기`: `youtube-nocookie.com/embed/{ID}?rel=0&playsinline=1&autoplay=0` 를 새 창으로 열어 피드·댓글·추천을 건너뜁니다.
  - `여기에서 재생` / `닫기`: 허브 안에 16:9 `<iframe>`을 만들고, 닫으면 `about:blank`로 보낸 뒤 DOM에서 제거해 구형 아이패드 메모리를 회수합니다. 입력칸에서 Enter로도 재생됩니다.
  - 최근 재생 목록: `localStorage` 키 `ipadhub.v1.ytHistory`에 최근 5개(최신이 위, 중복은 맨 위로 이동). 각 항목에 `열기`·`여기 재생`·`삭제`, `전체 지우기` 버튼.
  - 안내: 피드·추천 없이 영상만 가볍게 엽니다. iOS 8.4.1 사파리에서는 일부 영상이 제한될 수 있어요.
- 📝 로컬 한 줄 메모(이 기기에만 자동 저장, 기기 간 공유는 공유 메모장 이용)
- 📰 오늘의 뉴스 (글자 전용, 도구 탭 맨 아래)
  - 같은 출처 스냅샷 `news.json`(날씨 `weather.json`과 같은 구조·같은 주기)을 읽어 제목·출처·시각·**짧은 본문 요약**을 최대 30건 표시합니다(이미지·HTML 없음, 전부 텍스트).
  - **인앱 기사 뷰어(`#newsReader`)**: 기사 행(버튼)을 누르면 외부 사이트로 튕기지 않고 `#newsBox` 안에서 바로 **제목 · 출처 · 날짜/시각 · 글자 전용 본문**을 보여 줍니다. 상·하단에 `← 목록으로`(44px)와 `원문 열기 ↗`(`<a target="_blank" rel="noopener noreferrer">`, 정규화된 `https://` 링크가 있을 때만 표시) 버튼.
  - 요약이 짧은 기사에는 `전체 기사는 '원문 열기'에서 확인하세요.` 한 줄 안내를 함께 보여 주고, 요약이 아예 없는 기사는 `이 기사는 요약이 없어요…` 안내를 보여 줍니다.
  - 도구 탭 글자 크기(`작게`~`아주 크게`)가 뉴스 목록과 인앱 기사 본문에도 그대로 적용됩니다.
  - 10분마다 자동 확인(`ipadhub.v1.news`에 캐시), ↻ 버튼으로 즉시 새로고침(읽던 기사는 그대로 유지). 90분 넘으면 `오래된 정보`, 실패 시 `뉴스 연결 실패 (HTTP 0 / XHR)` 같은 간결한 원인 힌트를 표시합니다(날씨와 같은 어투).
  - 참고: 예전처럼 기사 행이 `target="_blank"` 링크였다면 iOS 8.4.1 홈 화면 웹앱(standalone)에서는 새 창이 열리지 않거나 원문 사이트가 구형 TLS로 막혀 "링크가 연결되지 않는" 것처럼 보일 수 있어, 기사 보기를 허브 안으로 옮겼습니다. 원문은 뷰어의 `원문 열기 ↗`로 엽니다.

### 🔤 탭별 글자 크기
- 5개 탭(`시계`·`타이머`·`도구`·`라디오`·`캘린더`) **각각 따로** 글자 크기를 기억합니다(`localStorage` 키 `ipadhub.v1.fontScale`, 예: `{"clock":1,"timer":1,"tools":1,"radio":1,"calendar":1}`). 시계 탭의 글자 크기는 카시오 전자시계 모양의 7세그먼트 숫자와 위·아래 글자에도 똑같이 적용됩니다.
- 단계 4종: `작게`(0 · `fs-sm`) · `보통`(1 · 기본) · `크게`(2 · `fs-lg`) · `아주 크게`(3 · `fs-xl`). 현재 단계 버튼이 테마 강조색(`tOn`)으로 표시되고, 버튼 높이는 44px입니다.
- 조절 바: 시계 탭은 기존 설정 바의 첫 줄(전체화면·D-Day 옆)에 `가` 라벨과 4버튼, 나머지 4탭은 패널 맨 위에 깔끔한 1줄 바(`#fsBar-timer`·`#fsBar-tools`·`#fsBar-radio`·`#fsBar-calendar`).
- CSS 변수 없이 **클래스 기반**으로 구현: 각 패널 루트(`#pane-clock` 등)에 `fs-sm` / (기본) / `fs-lg` / `fs-xl` 클래스를 붙여 그 탭의 글자만 바꿉니다(iOS 8.4.1 안전).
- 시계 탭 **전체화면**에서는 글자 크기 바가 숨겨지고, 확대 비율만 시계 숫자에 반영됩니다(1024×768처럼 높이가 짧은 화면·12시간제에서도 세로로 잘리지 않게 확대 폭을 조정).
- 세 뷰포트(1024×768 · 768×1024 · 375×667)에서 `아주 크게`까지 가로 넘침 0 · 버튼 잘림 0.

### 📅 캘린더 (PIN 잠금 · 비공개 연동)
- 다섯 번째 탭 `📅 캘린더` — **PIN 잠금** 뒤에서만 개인 일정을 봅니다. 공개 저장소(이 저장소)에는 **일정 데이터도 PIN도 전혀 들어 있지 않습니다.**
- **잠금 화면**: 숫자 PIN 입력(`type=password`, `inputmode=numeric`, 4~8자리) + `잠금 해제`. Enter로도 해제. 틀린 PIN·시도 초과·PIN 미설정·응답 없음(15초)·연결 오류·형식 오류마다 안내 문구가 뜹니다.
  - `⚙ 서버 주소 설정`(접이식)에서 `/exec` 주소를 바꿀 수 있습니다(`localStorage` 키 `ipadhub.v1.calServer`, 비우면 내장 기본 주소). 기본 주소는 배포된 Apps Script 웹앱 `/exec`가 내장돼 있습니다.
- **잠금 해제 후**:
  - **월간 달력**: `‹ 2026년 12월 ›` 이전·다음 달 + `오늘` 버튼, 오늘 날짜 강조(테마 강조색 원), 공휴일은 빨간 숫자·빨간 점·(넓은 화면에서) 공휴일 이름, 일정 있는 날짜에 구분 색 점(Personal·자기랑나랑·공휴일·Google). 날짜를 누르면 그 날 일정만 아래 목록에 표시되고 `↩ 다가오는 일정`으로 되돌아옵니다.
  - **다가오는 일정**: 오늘 이후 일정을 날짜별로 묶어 시간순 표시(오늘 묶음에 `오늘` 배지). 15개씩 `더 보기`, 종일·시간 범위·`📍 장소` 표시, 배지 색으로 구분.
  - **↻ 새로고침**(갱신 시각 `갱신 HH:MM · 일정 N개 · 데이터 …`), **🔒 잠금**(메모리·DOM·`sessionStorage`의 PIN을 즉시 비우고 잠금 화면으로).
  - 테마 5종(앰버·레드·그린·화이트·LCD)과 연동: 오늘 원·선택한 날짜 테두리 색이 테마 강조색을 따릅니다.
- **연결 방식(JSONP)**: iOS 8.4.1 사파리 호환을 위해 `script` 태그 JSONP(`callback=` + 캐시 방지 `_=`)로만 호출하고, 15초 타임아웃·오류 안내를 둡니다.
  - 요청: `GET <exec>?action=events&pin=…&callback=…` → `{ ok, v, updatedAt, fileModifiedAt, range, events:[{id,title,start,end,allDay,cal,calLabel,location?}], count, live, serverTime }`
  - `action=ping`은 `{ ok, pinSet }`만 반환하며 일정 데이터는 노출하지 않습니다. 틀린 PIN은 `forbidden`, 10분 30회 초과 시 `too_many_attempts`.
  - 서버(Apps Script, 비공개 프로젝트 `허브 캘린더`)는 스크립트 속성 `CAL_PIN`을 검증한 뒤 내 Google Drive의 **비공개** `ipad-hub-calendar.json`을 읽어 반환합니다. 선택 옵션 `&live=1`을 주면 `CalendarApp`의 Google Calendar(`CAL_LIVE_NAMES`, 기본 `primary`, 예: `primary,대한민국의 휴일`)의 실시간 일정을 제목+시작이 같은 것만 빼고 병합합니다(허브 화면은 기본 `live` 없이 Drive JSON만 요청).
  - 일정 데이터는 **비공개 Drive 파일 하나**에서만 나옵니다(공개 저장소·Pages에는 없음). 갱신하려면 Drive의 `ipad-hub-calendar.json`을 바꾸고 허브에서 `↻ 새로고침`.
- **저장 범위**: 일정·PIN은 메모리와 `sessionStorage`(`ipadhub.cal.pin`)에만 잠시 두고, `localStorage`에는 일정 캐시를 두지 않습니다. `🔒 잠금` 또는 탭을 닫으면 사라집니다. 새로고침(재접속) 시에는 `sessionStorage`의 PIN으로 다시 불러옵니다.

## 사용 메모
- 아이패드 사파리에서 공유 → **홈 화면에 추가**를 하면 전체 화면 앱처럼 실행됩니다(`apple-mobile-web-app-capable`, `apple-mobile-web-app-title` = `미니 허브`, `status-bar-style` = `black`).
- 모든 설정·D-Day·바로가기·메모·유튜브 최근 목록·날씨 위치와 캐시·탭별 글자 크기(`ipadhub.v1.fontScale`)·시계 모양(`ipadhub.v1.clockStyle`)·테마(`ipadhub.v1.theme`, `lcd` 포함)는 기기 `localStorage`에 저장됩니다(`ipadhub.v1.*`). 사파리 방문 기록/데이터를 지우면 초기화됩니다.
- 📅 캘린더는 예외로, PIN과 일정은 `sessionStorage`·메모리에만 두고 `localStorage`에는 캐시를 남기지 않습니다. 서버 주소만 `ipadhub.v1.calServer`에 저장됩니다.
- 아이폰 폭(375px)에서도 열리며, 가로 1024×768 · 세로 768×1024에 맞춰 글자 크기가 조정됩니다.
- 날씨 데이터: `.github/workflows/weather.yml`(매 10분) + `scripts/weather_snapshot.py` → `gh-pages`의 `weather.json`. Actions가 멈추면 `weather.json`이 낡아(90분 후 `오래된 정보`) 앱은 Open-Meteo 직접 호출(인증서 신뢰되는 기기만)과 캐시로 버팁니다.
- 뉴스 데이터: 같은 워크플로가 `scripts/news_snapshot.py`로 연합뉴스·SBS·한겨레·경향·조선·매일경제·노컷·오마이·BBC 코리아의 공개 RSS를 서버에서 읽어 `gh-pages`의 `news.json`에 커밋합니다(최대 30건, 출처당 4건). 항목 필드: `title`·`source`·`when`·`published`·`url`(정규화한 절대 `https://` 주소, `link`에 같은 값 병기)·`body`(RSS `description`/`summary`/`content:encoded`에서 태그·광고·이미지를 걷어낸 글자 전용 요약, 최대 600자. RSS에 글이 없는 피드는 기사 페이지의 meta description으로 보완). 한 피드가 실패하면 그 피드만 건너뜁니다. `weather.json`·`news.json` 둘 다 한 워크플로에서 갱신하도록 바뀐 정본은 `verify/update-snapshots.yml` 사본에 있습니다 — GitHub App 토큰으로는 `.github/workflows/*`를 푸시할 수 없어, GitHub 웹에서 `.github/workflows/weather.yml`에 한 번 붙여넣어야 합니다(워크플로 내용은 그대로이고, 최신 `news_snapshot.py`를 `main`에서 실행하므로 스크립트만 바뀌면 별도 수정이 필요 없습니다).
- 실기기(아이패드 미니 1세대 iOS 8.4.1)에서의 육안 확인은 아직 별도입니다. 검증은 ES5 정적 검사(esprima)와 데스크톱 Chromium(Playwright, iOS 8.4.1 UA 에뮬레이션 포함)으로 했습니다. iOS 8.4.1 신뢰 저장소(2015051300)에 ISRG Root X1/X2·USERTrust·Sectigo 가 없음을 Apple 공개 목록으로 확인했고, 그래서 날씨는 같은 출처 스냅샷을 1순위로 씁니다.
