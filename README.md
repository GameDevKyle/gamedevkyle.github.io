# Hobinary Studio

[게임 목록](https://gamedevkyle.github.io/) · [스튜디오](https://gamedevkyle.github.io/studio/) · [개인정보 처리방침](https://gamedevkyle.github.io/privacy/) · [계정 및 데이터 삭제 요청 안내](https://gamedevkyle.github.io/account-deletion/)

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

현재 두 안내 문서는 심연의 주사위에 적용됩니다. 각 문서의 제목과 번호가 있는 소제목에서 목차를 생성합니다. AdMob용 `app-ads.txt`는 사이트 루트에 유지합니다.
