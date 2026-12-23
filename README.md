# Hobinary Studio

[스튜디오 소개와 연혁](https://gamedevkyle.github.io/studio/) · [게임 목록](https://gamedevkyle.github.io/) · [소식](https://gamedevkyle.github.io/news/) · [게임별 개인정보 안내](https://gamedevkyle.github.io/policies/)

GitHub Pages에서 루트 경로로 서비스하는 정적 사이트입니다. 공통 레이아웃과 본문은 `_src/`에서 수정합니다. Python 3 표준 라이브러리로 HTML을 만든 뒤 변경된 소스와 생성된 HTML을 함께 커밋합니다.

```sh
python3 _src/build.py
python3 -m http.server 8554 --bind 127.0.0.1
```

## 게임 추가

1. `_src/games.json`에 고유한 영문 slug와 게임 정보, 이미지 경로를 추가합니다. 목록 순서가 표시 순서입니다.
2. `_src/{slug}.html`에 게임 본문을, `_src/{slug}.dialogs.html`에 게임별 대화상자를 작성합니다. 대화상자가 없으면 빈 파일로 둡니다.
3. 영상이 있으면 trailer 경로와 `_src/{slug}.trailer.html`을 추가합니다. 대화상자 ID는 `trailer-{slug}`로 지정합니다. 영상이 없으면 trailer 키를 생략합니다.
4. 빌드 후 홈과 `/games/{slug}/`에서 모바일과 데스크톱 화면을 확인합니다. 새 게임에 적용되는 개인정보 처리방침과 삭제 절차를 별도로 검토합니다.

각 게임의 `policies` 목록에는 해당 게임에 적용하는 문서만 지정합니다. 지원하는 키는 `privacy`와 `account-deletion`입니다. 원문 파일을 `_src/policies/{slug}/{key}.html`에 두면 `/games/{slug}/{key}/`에 게시됩니다. 문서끼리 링크할 때는 `$gamePath/privacy/`와 `$gamePath/account-deletion/`을 사용합니다. 문서가 없으면 빌드가 실패합니다. 다른 게임의 문서를 대신 사용하지 않습니다.

이전 `/privacy/`와 `/account-deletion/`은 기존 설치 버전과 스토어에서 계속 열리도록 심연의 주사위 문서를 직접 제공합니다. AdMob용 `app-ads.txt`는 사이트 루트에 유지합니다.

## 소식 및 연혁

- `_src/history.json`에 주요 이정표의 연월(YYYY-MM)과 제목, 선택 사항인 링크를 추가합니다. 최신 기록부터 연도별로 표시합니다.
- 홈페이지 공지와 채널 소개는 `_src/news.html`에서 관리합니다. 유튜브 게시글은 `_src/posts.json`의 공개 글만 표시합니다. 각 항목에 유튜브 게시물 ID인 `id`, 시간대가 있는 게시 시각 `published`, 본문 `text`를 넣습니다.
- [YouTube posts.list](https://developers.google.com/youtube/data/reference/rest/v3/posts/list)는 승인된 프로젝트만 이용할 수 있습니다. 승인 후 로컬 환경 변수 `YOUTUBE_API_KEY`에 키를 설정하고 `python3 _src/youtube_posts.py`를 실행하면 채널의 공개 게시물 최대 10건으로 파일을 갱신합니다. 키는 저장소에 넣지 않습니다. 요청이 실패하면 기존 파일이 유지됩니다. 위 빌드 절차를 거쳐 소식 페이지를 검토하고 게시합니다. 이 API 방식은 선택 사항입니다.

### 유튜브 자동 동기화

GitHub Actions의 Sync public YouTube updates가 6시간마다 공개 채널의 동영상, 쇼츠, 게시물 각 탭의 첫 화면을 읽습니다. Actions에서 수동 실행할 수도 있습니다. 로그인이나 API 키가 필요하지 않습니다. 공개 페이지 구조가 바뀌거나 접근이 차단되면 해당 탭의 기존 목록을 유지합니다. 모든 탭 조회가 실패하면 작업이 실패합니다. 비공개 전환이나 삭제 후 탭 자체가 사라진 경우에는 캐시를 직접 확인하세요.

- 원본 목록은 `_src/channel.json`에 저장합니다. 게시물은 최대 2,000자까지 저장합니다. 목록이 변경되면 HTML을 다시 만들고 GitHub Pages 빌드를 요청합니다.
- `_src/channel.py`에서 영상 제목과 게시물 본문을 게임 이름과 slug에 대조합니다. 공백, 문장 부호와 대소문자를 무시합니다. 관련 게임을 찾지 못한 항목은 소식에만 표시합니다.
- 첫 트레일러와 모집 글은 ID별로 요약문과 이미지를 지정했습니다. 모집 종료 또는 조건 변경 시 이 요약문과 테스트 안내도 함께 수정하세요.
