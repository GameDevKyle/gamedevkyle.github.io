# Hobinary Studio

[스튜디오 소개와 연혁](https://gamedevkyle.github.io/) · [게임 목록](https://gamedevkyle.github.io/games/) · [소식](https://gamedevkyle.github.io/news/) · [게임별 약관·개인정보 안내](https://gamedevkyle.github.io/policies/)

GitHub Pages에서 루트 경로로 서비스하는 정적 사이트입니다. 공통 레이아웃과 본문은 `_src/`에서 수정합니다. Python 3 표준 라이브러리로 HTML을 만든 뒤 변경된 소스와 생성된 HTML을 함께 커밋합니다.

```sh
python3 _src/build.py
python3 -m http.server 8554 --bind 127.0.0.1
```

## 홍보용 스크린샷

최신 게임에서 직접 촬영한 플레이 장면을 사용합니다. 첫 장은 게임을 해 보고 싶게 만드는 순간으로 고르고, 이어지는 장면은 서로 다른 재미를 보여 줍니다. 시작 메뉴와 개발 기록은 제외하고 닉네임과 제작용 표시가 보이지 않는지 확인합니다. 모바일과 데스크톱에서 원본 비율과 확대 화면을 확인합니다.

버림받은 여명은 `GameDevKyle/The-Forsaken-Dawn`의 `develop` 브랜치에서 README의 최신 플레이 버전을 확인합니다. 현재 촬영 경로는 `prototype/index.html`이며 루트 `index.html`은 회귀 테스트용 보존판입니다.

## 게임 소개 임시 숨김

`_src/games.json`의 해당 게임에 `"hidden": true`를 설정하고 빌드하면 홈, 게임 목록, 개발 소식에서 빠지고 기존 상세 주소는 게임 목록으로 연결됩니다. 다시 공개할 때는 소개와 소식을 검토한 뒤 `hidden` 항목을 지우고 빌드합니다.

## 게임 추가

1. `_src/games.json`에 고유한 영문 slug와 게임 정보, 이미지 경로를 추가합니다. 목록 순서가 표시 순서입니다.
2. `_src/{slug}.html`에 게임 본문을, `_src/{slug}.dialogs.html`에 게임별 대화상자를 작성합니다. 대화상자가 없으면 빈 파일로 둡니다.
3. 영상이 있으면 trailer 경로와 `_src/{slug}.trailer.html`을 추가합니다. 대화상자 ID는 `trailer-{slug}`로 지정합니다. 영상이 없으면 trailer 키를 생략합니다.
4. 빌드 후 홈, `/games/`와 `/games/{slug}/`에서 모바일과 데스크톱 화면을 확인합니다. 새 게임에 적용되는 개인정보 처리방침과 삭제 절차를 별도로 검토합니다.

각 게임의 `policies` 목록에는 해당 게임에 적용하는 문서만 지정합니다. 지원하는 키는 `terms`(이용약관), `privacy`, `account-deletion`입니다. 원문 파일을 `_src/policies/{slug}/{key}.html`에 두면 `/games/{slug}/{key}/`에 게시됩니다. 문서끼리 링크할 때는 `$gamePath/privacy/`와 `$gamePath/account-deletion/`을 사용합니다. 문서가 없으면 빌드가 실패합니다. 다른 게임의 문서를 대신 사용하지 않습니다.

Era of Chaos의 세 문서는 게임 안 약관·방침과 같은 글입니다. 게임의 약관이나 방침이 바뀌어 배포되면 이 문서도 함께 고칩니다.

이전 `/privacy/`와 `/account-deletion/`은 기존 설치 버전과 스토어에서 계속 열리도록 심연의 주사위 문서를 직접 제공합니다. AdMob용 `app-ads.txt`는 사이트 루트에 유지합니다.

## 소식 및 연혁

- `_src/history.json`에 주요 이정표의 연월(YYYY-MM)과 제목, 선택 사항인 링크를 추가합니다. 최신 기록부터 연도별로 표시합니다.
- 홈페이지 공지와 채널 소개는 `_src/news.html`에서 관리합니다. 유튜브 게시글은 `_src/posts.json`의 공개 글만 표시합니다. 각 항목에 유튜브 게시물 ID인 `id`, 시간대가 있는 게시 시각 `published`, 본문 `text`를 넣습니다.
- [YouTube posts.list](https://developers.google.com/youtube/data/reference/rest/v3/posts/list)는 승인된 프로젝트만 이용할 수 있습니다. 승인 후 로컬 환경 변수 `YOUTUBE_API_KEY`에 키를 설정하고 `python3 _src/youtube_posts.py`를 실행하면 채널의 공개 게시물 최대 10건으로 파일을 갱신합니다. 키는 저장소에 넣지 않습니다. 요청이 실패하면 기존 파일이 유지됩니다. 위 빌드 절차를 거쳐 소식 페이지를 검토하고 게시합니다. 이 API 방식은 선택 사항입니다.

### 유튜브 수동 동기화

GitHub Actions에서 Sync public YouTube updates를 수동으로 실행하면 공개 채널의 동영상, 쇼츠, 게시물 각 탭의 첫 화면을 읽습니다. 변경된 목록은 실행 시 홈페이지에 게시됩니다. 로그인이나 API 키가 필요하지 않습니다. 공개 페이지 구조가 바뀌거나 접근이 차단되면 해당 탭의 기존 목록을 유지합니다. 모든 탭 조회가 실패하면 작업이 실패합니다. 비공개 전환이나 삭제 후 탭 자체가 사라진 경우에는 캐시를 직접 확인하세요.

- 원본 목록은 `_src/channel.json`에 저장합니다. 게시물은 최대 2,000자까지 저장합니다. 목록이 변경되면 HTML을 다시 만들고 GitHub Pages 빌드를 요청합니다.
- `_src/channel.py`에서 영상 제목과 게시물 본문을 게임 이름과 slug에 대조합니다. 공백, 문장 부호와 대소문자를 무시합니다. 관련 게임을 찾지 못한 항목은 소식에만 표시합니다.
- 첫 트레일러와 모집 글은 ID별로 요약문과 이미지를 지정했습니다. 모집 종료 또는 조건 변경 시 이 요약문과 테스트 안내도 함께 수정하세요.

### 게임별 개발 현황 및 출시 정보

게임별 개발 소식은 수동으로 선별합니다. 출시, 테스트 단계 전환, 신규 모드나 주요 챕터 등 플레이어에게 중요한 변화만 알립니다. 오류 수정, 수치 조정, 그림이나 문구 교체, 내부 빌드 등은 개별 게시하거나 보고하지 않습니다.

- `status`와 `release`에 확인된 개발 단계와 출시 정보를 기록합니다.
- `updates`는 최신순입니다. 소식과 게임 상세에는 `major`가 true인 첫 항목의 제목만 공통으로 표시하며 상세에서 요약을 덧붙입니다. 관련 변화는 한 건으로 묶고 버전과 빌드 번호는 생략합니다.
- 확인할 수 없는 정보는 이전 값을 유지합니다. 비공개 자료의 원문이나 내부 링크는 게시하지 않습니다. 공개 단계가 바뀌면 기존 모집 안내와 참여 경로도 함께 점검합니다.

### 변경 감지와 AI 분석

[Studio change check](https://github.com/GameDevKyle/gamedevkyle.github.io/actions/workflows/studio.yml)는 Run workflow로 직접 실행할 때만 동작합니다. 수동 실행 시 변경 사항이 게시될 수 있습니다. 기존 채팅의 주기적 AI 작업은 중지했습니다.

[Actions secrets](https://github.com/GameDevKyle/gamedevkyle.github.io/settings/secrets/actions)에 만료 기한이 있는 GitHub fine-grained PAT 두 개를 따로 등록합니다. 시크릿이 없으면 자체 테스트만 수행합니다.

- REPO_LIST는 GameDevKyle의 All repositories, Metadata 읽기만 허용합니다. 개인 계정 소유 저장소 목록 확인에 사용합니다.
- GAMES_READ는 승인한 게임 저장소만 선택하고 Contents 읽기만 허용합니다. 게임 저장소에 대한 쓰기 권한은 필요 없습니다.
- 주요 소식 후보가 있을 때만 Actions 실행기에 Qwen2.5 1.5B Instruct를 내려받고 네트워크를 차단한 별도 프로세스에서 추론합니다. GitHub Actions 실행 시간이 소요됩니다.

기본 브랜치의 최근 커밋 50건과 초안을 제외한 최근 릴리스의 지문을 비교합니다. 수동 점검에서 새 커밋 제목이 `HOBINARY_MAJOR: `로 시작할 때만 공개용 요약 후보로 사용합니다. 일반 커밋과 릴리스 이름은 분석하지 않습니다. 표시한 제목에 민감한 내용을 쓰지 마세요. 모델의 요약은 검사를 거쳐 게시됩니다. AI가 출시를 결정하지 않습니다. 공개를 확정한 정식 GitHub Release의 본문에 아래 형식으로 한 줄을 넣으면 단계와 출시 문구를 갱신합니다. 프리릴리스와 초안은 출시 정보에 사용하지 않습니다.

```text
HOBINARY_PUBLIC: {"status":"정식 출시","release":"Android 출시"}
```

승인 목록은 .github/studio/baseline.json의 approved입니다. 키는 숫자 저장소 ID의 SHA-256 값, 값은 홈페이지 게임 slug입니다. seen에는 최초 비교용 지문을 둡니다. 후속 상태는 Actions 캐시에 지문으로만 보관하며 캐시가 사라지면 최초 기준 이후 변경을 재검사합니다.

새 저장소는 이름을 노출하지 않고 Actions의 New repository approval required 단계에서 실패 알림을 한 번 발생시킵니다. GitHub Actions 실패 알림을 켜 두세요. 신규 후보는 게임 여부와 무관하게 확인이 필요합니다. 소유자가 채팅에서 특정 게임 추가를 승인하면 홈페이지 등록, approved 및 seen 갱신, GAMES_READ 접근 목록 추가가 필요합니다. 제외 대상은 ignore에 지문만 기록합니다. 시크릿 권한만 늘려도 승인 목록에 없는 저장소의 내용은 조회하지 않습니다.
