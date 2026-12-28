"""Render cached channel entries on the news page and matching game pages."""
import re
from html import escape

ROOT = "https://www.youtube.com/"
HANDLE = ROOT + "@HobinaryStudio"
BETA = "UgkxB6cNIrAd0ms_e5-5XABExajeLAc7GBfA"
TRAILER = "6QWD8BuTCSY"
LABELS = {"posts": "게시물", "shorts": "쇼츠", "videos": "영상"}
PATHS = {"posts": "post/", "shorts": "shorts/", "videos": "watch?v="}


def matches(game, content):
    def compact(value):
        return re.sub(r"[\W_]", "", value.casefold())

    names = [game["name"], game["slug"]]
    if not game["name"].isascii():
        names.append(game["english"])
    return any(compact(name) in compact(content) for name in names)


def link(url, label):
    return (f'<a class="text-link" target="_blank" rel="noopener" href="{url}">{label}'
            ' <svg aria-hidden="true"><use href="#out"/></svg></a>')


def listings(feed, catalog, game=None):
    cards = []
    seen = set()
    for kind, label in LABELS.items():
        for key, content in feed.get(kind, {}).items():
            if not re.fullmatch(r'[A-Za-z0-9_-]{10,80}', key):
                raise ValueError('Invalid YouTube ID')
            if key in seen or (game and not matches(game, content)):
                continue
            seen.add(key)
            related = [g for g in catalog if matches(g, content)]
            url = ROOT + PATHS[kind] + key
            title, _, summary = content.partition('\n')
            anchor = 'yt-' + key
            image = related[0]['cover'] if related else '/assets/studio-morning.webp'
            action = ''
            if key == BETA:
                anchor, image = 'beta', '/assets/screens/dice-of-abyss/party.webp'
                title = '심연의 주사위 비공개 테스트'
                summary = 'Android 테스터 20명 내외를 충원 시까지 모집합니다. 참여는 무료이며, 최소 14일 동안 Google 그룹 가입과 테스트 참여를 유지해 주세요.'
                action = '<a class="text-link" href="/games/dice-of-abyss/#join">참여 방법 보기 →</a>'
                if game:
                    action = action.replace("<a ", '<a data-open="join" ')
            elif key == TRAILER:
                anchor, image = 'trailer', '/assets/poster.jpg?v=wide1'
                title = '주사위 한 번에 운명이 바뀐다'
                summary = '초기 버전의 전투를 담은 유튜브 쇼츠입니다. 다음 버전의 가로 화면은 게임 소개에서 트레일러로 만나보세요.'
            elif kind != 'posts':
                image = f'https://i.ytimg.com/vi/{key}/hqdefault.jpg'
            if not game and not action:
                action = ''.join(f'<a class="text-link" href="/games/{g["slug"]}/">{escape(g["name"])} 소개 →</a>'
                                 for g in related)
            excerpt = f'<p class="excerpt">{escape(summary.strip())}</p>' if summary.strip() else ''
            cards.append(f'''          <article id="{anchor}">
            <img loading="lazy" src="{image}" alt="">
            <div>
              <p class="category">YouTube · {label}</p>
              <h2>{escape(title)}</h2>
              {excerpt}
              {link(url, '유튜브 ' + label + ' 보기')}
              {action}
            </div>
          </article>''')
    return '\n'.join(cards).replace('\n              \n', '\n')


def game_section(feed, catalog, game):
    rows = listings(feed, catalog, game)
    if not rows:
        rows = '<p>공식 채널에서 스튜디오의 영상과 게시물을 확인하세요.</p>'
    return f'''
    <section class="wrap section news" id="youtube-news" aria-labelledby="youtube-heading">
      <div class="section-head"><h2 id="youtube-heading">유튜브 소식</h2></div>
      <div class="board">
{rows}
      </div>
      <a class="text-link" href="/news/">스튜디오 소식 전체 보기 →</a>
      {link(HANDLE, '공식 채널 방문하기')}
      {link(HANDLE + '/posts', '채널 게시물 보기')}
    </section>'''
