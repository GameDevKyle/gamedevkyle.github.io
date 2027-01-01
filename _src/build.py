"""Render the public HTML with Python 3. No network or third-party modules needed."""
import json
import re
from html import escape
from pathlib import Path
from string import Template

from sections import progress, directory_row, policy_links, timeline
from youtube_posts import board
from channel import game_section, listings

HERE = Path(__file__).resolve().parent


def source(name):
    return (HERE / name).read_text(encoding="utf-8").rstrip()


def render(path, title, description, body, dialogs="", image="/assets/studio-morning.webp", tab="", game=None, alias=None):
    selected = ' aria-current="page"'
    page = Template(source("base.html")).substitute(
        title=escape(title), description=escape(description), path=path, image=image,
        games=selected if tab == "games" else "", studio=selected if tab == "studio" else "",
        news=selected if tab == "news" else "",
        policies=policy_links(game) if game and game["policies"] else '<a href="/policies/">게임별 약관·개인정보 안내</a>',
        body=body, dialogs=dialogs)
    for url in [path] + ([alias] if alias else []):
        target = HERE.parent / url.strip("/") / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(page + "\n", encoding="utf-8")


def games(catalog, feed):
    categories, trailers = {}, []
    if len({game["slug"] for game in catalog}) != len(catalog):
        raise ValueError("Game slugs must be unique")
    for game in catalog:
        slug = game["slug"]
        video = ""
        body = source(slug + ".html")
        dialogs = source(slug + ".dialogs.html")
        if game.get("trailer"):
            video = ('<a class="card-video" aria-label="트레일러 보기" title="트레일러 보기" href="' + escape(game["trailer"]) +
                     '" data-open="trailer-' + slug + '"><svg class="play" aria-hidden="true" '
                     'viewBox="0 0 24 24"><path d="M5 3v18l16-9z"/></svg></a>')
            trailer = source(slug + ".trailer.html").replace("$trailer", escape(game["trailer"]))
            trailers.append(trailer)
            dialogs += "\n" + trailer
            body = body.replace("$trailer", escape(game["trailer"]))
        body = body.replace("$genre", escape(game["genre"])).replace("$status", escape(game["status"]))
        if game["status"] or game["release"]:
            body += f"""
    <section id="updates" class="wrap news" aria-labelledby="update-title">
      <div class="section-head"><h2 id="update-title">개발 현황과 출시 정보</h2></div>
      <p class="category">{escape(game["status"])} · {escape(game["release"])}</p>
      <div class="board">
{progress(game)}
      </div>
    </section>"""
        body += game_section(feed, catalog, game)
        categories.setdefault(game.get("category", game["genre"]), []).append(Template(source("card.html")).substitute(
            video=("\n                " + video if video else ""), **{k: escape(v) for k, v in game.items() if isinstance(v, str)}))
        render(f"/games/{slug}/", game["name"] + (": " if game["name"].isascii() else " · ") + game["english"] + " | Hobinary Studio",
               game["pitch"] + " " + game["status"], body, dialogs, game["share"], "games", game)
        for key in game["policies"]:
            policy(game, key)
    rows = "\n".join(directory_row(game) for game in catalog if game["policies"])
    render("/policies/", "게임별 약관·개인정보 안내 | Hobinary Studio",
           "Hobinary Studio 게임별 이용약관, 개인정보 처리방침과 계정 삭제 안내입니다.",
           Template(source("policies.html")).substitute(rows=rows))
    links, sections = [], []
    for i, (category, cards) in enumerate(categories.items(), 1):
        label = escape(category)
        links.append(f'<a href="#genre-{i}">{label}</a>')
        sections.append(f'''        <section id="genre-{i}" class="genre-section" aria-labelledby="genre-title-{i}">
          <h2 id="genre-title-{i}">{label}</h2>
          <div class="catalog">
{chr(10).join(cards)}
          </div>
        </section>''')
    render("/games/", "Hobinary Studio | 게임", ", ".join(game["name"] for game in catalog) + " 등 Hobinary Studio의 게임을 소개합니다.",
           Template(source("home.html")).substitute(links=" ".join(links), sections="\n".join(sections)), "\n".join(trailers), tab="games")


def policy(game, key):
    slug = game["slug"]
    path = "/games/" + slug
    article = source(f"policies/{slug}/{key}.html").replace("$gamePath", path)
    name = escape(game["name"])
    title = re.search(r"<h1>(.+)</h1>", article).group(1)
    links = "\n".join(f'<a href="#{key}">{text}</a>'
                      for key, text in re.findall(r'<h2 id="([^"]+)">(.+)</h2>', article))
    body = f'''    <div class="wrap policy">
      <aside><a class="back" href="{path}/">‹ {name}</a>
        <details open><summary>목차</summary>{links}</details>
      </aside>
      <article>{article}
        <a class="text-link" href="#top">맨 위로 ↑</a>
      </article>
    </div>'''
    # Existing Play and in-app URLs must still work without scripts or redirects.
    alias = f"/{key}/" if slug == "dice-of-abyss" else None
    render(f"{path}/{key}/", title + " | " + game["name"] + " · Hobinary Studio",
           game["name"] + " " + title, body, image=game["share"], tab="games", game=game, alias=alias)


if __name__ == "__main__":
    entries = json.loads(source("games.json"))
    catalog = [game for game in entries if not game.get("hidden")]
    for game in entries:
        if game.get("hidden"):
            # Replace the previously published page even when rebuilding in place.
            target = HERE.parent / "games" / game["slug"] / "index.html"
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(source("hidden.html") + "\n", encoding="utf-8")
    feed = json.loads(source("channel.json"))
    games(catalog, feed)
    posts = [p for p in json.loads(source("posts.json")) if p["id"] not in feed.get("posts", {})]
    history = timeline(json.loads(source("history.json")))
    featured = "\n".join(
        f'<a href="/games/{escape(g["slug"])}/"><span class="cover"><img src="{escape(g["cover"])}" alt=""></span>'
        f'<strong>{escape(g["name"])} <svg aria-hidden="true"><use href="#arrow"/></svg></strong></a>'
        for g in catalog
    )
    render("/", "스튜디오 소개 | Hobinary Studio", "Hobinary Studio 소개와 연혁입니다.",
           Template(source("studio.html")).substitute(history=history, featured=featured), tab="studio", alias="/studio/")
    updates = "\n".join(progress(game, overview=True) for game in catalog if game.get("updates"))
    render("/news/", "소식 | Hobinary Studio", "게임 소식과 Hobinary Studio 유튜브 채널을 만나보세요.",
           Template(source("news.html")).substitute(updates=updates, channel=listings(feed, catalog), posts=board(posts)), tab="news")
