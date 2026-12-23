"""Render the public HTML with Python 3. No network or third-party modules needed."""
import json
import re
from html import escape
from pathlib import Path
from string import Template

HERE = Path(__file__).resolve().parent


def source(name):
    return (HERE / name).read_text(encoding="utf-8").rstrip()


def render(path, title, description, body, dialogs="", image="/assets/studio.webp", tab=""):
    selected = ' aria-current="page"'
    page = Template(source("base.html")).substitute(
        title=escape(title), description=escape(description), path=path, image=image,
        games=selected if tab == "games" else "", studio=selected if tab == "studio" else "",
        body=body, dialogs=dialogs)
    target = HERE.parent / path.strip("/") / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(page + "\n", encoding="utf-8")


def games():
    cards, trailers = [], []
    for game in json.loads(source("games.json")):
        slug = game["slug"]
        video = ""
        body = source(slug + ".html")
        dialogs = source(slug + ".dialogs.html")
        if game.get("trailer"):
            video = ('<a class="button secondary" href="' + escape(game["trailer"]) +
                     '" data-open="trailer-' + slug + '"><svg class="play" aria-hidden="true" '
                     'viewBox="0 0 24 24"><path d="M5 3v18l16-9z"/></svg>트레일러 보기</a>')
            trailer = source(slug + ".trailer.html").replace("$trailer", escape(game["trailer"]))
            trailers.append(trailer)
            dialogs += "\n" + trailer
            body = body.replace("$trailer", escape(game["trailer"]))
        cards.append(Template(source("card.html")).substitute(
            video=video, **{k: escape(v) for k, v in game.items()}))
        render(f"/games/{slug}/", game["name"] + " · " + game["english"] + " | Hobinary Studio",
               game["pitch"] + " " + game["status"], body, dialogs, game["share"], "games")
    render("/", "Hobinary Studio | 게임", "Hobinary Studio의 게임과 트레일러, 테스트 참여 안내를 만나보세요.",
           Template(source("home.html")).substitute(cards="\n".join(cards)), "\n".join(trailers), tab="games")


def policy(slug, description):
    article = source(slug + ".html")
    title = re.search(r"<h1>(.+)</h1>", article).group(1)
    links = "\n".join(f'<a href="#{key}">{text}</a>'
                      for key, text in re.findall(r'<h2 id="([^"]+)">(.+)</h2>', article))
    body = f'''    <div class="wrap policy">
      <aside><a class="back" href="/games/dice-of-abyss/">‹ 심연의 주사위</a>
        <details open><summary>목차</summary>{links}</details>
      </aside>
      <article>{article}
        <a class="text-link" href="#top">맨 위로 ↑</a>
      </article>
    </div>'''
    render(f"/{slug}/", title + " | 심연의 주사위 · Hobinary Studio", description, body)


if __name__ == "__main__":
    games()
    render("/studio/", "스튜디오 소개 | Hobinary Studio", "작은 아이디어에서 시작되는 새로운 모험.",
           source("studio.html"), tab="studio")
    policy("privacy", "심연의 주사위의 개인정보 이용 목적, 보관 기간 및 이용자의 권리와 문의 방법입니다.")
    policy("account-deletion", "심연의 주사위 게임 계정과 데이터를 앱 또는 이메일로 삭제하는 방법입니다.")
