"""Shared HTML for the studio timeline and game-specific privacy documents."""
from datetime import datetime
from html import escape
from itertools import groupby

LABELS = {"terms": "이용약관", "privacy": "개인정보처리방침", "account-deletion": "계정 삭제 안내"}


def policy_links(game):
    base = f'/games/{game["slug"]}/'
    return "\n      ".join(f'<a href="{base}{key}/">{LABELS[key]}</a>'
                           for key in game["policies"])


def directory_row(game):
    return f'''      <article>
        <img src="{escape(game['cover'])}" alt="">
        <h2><a href="/games/{game['slug']}/">{escape(game['name'])}</a></h2>
        <div>{policy_links(game)}</div>
      </article>'''


def timeline(entries):
    years = []
    ordered = sorted(entries, key=lambda e: e["date"], reverse=True)
    for year, events in groupby(ordered, lambda e: e["date"][:4]):
        items = []
        for event in events:
            month = datetime.strptime(event["date"], "%Y-%m")
            title = escape(event["title"])
            if event.get("url"):
                title = f'<a href="{escape(event["url"])}">{title} <svg aria-hidden="true"><use href="#arrow"/></svg></a>'
            items.append(f'<li><time datetime="{month:%Y-%m}">{month.month}월</time><div>{title}</div></li>')
        years.append(f'<div class="year"><h3>{year}</h3><ul>{"".join(items)}</ul></div>')
    return "\n".join(years)


def progress(game, overview=False):
    """Show the latest highlight on the board and recent history on the game page."""
    rows = []
    for entry in game["updates"][:1 if overview else 4]:
        label = game["status"] if overview else "주요 업데이트"
        if entry["version"]:
            label += " · " + entry["version"]
        title = escape(entry["title"])
        if overview:
            name = escape(game["name"])
            url = f'/games/{game["slug"]}/#updates'
            rows.append(f'''          <article>
            <img src="{escape(game["cover"])}" alt="">
            <div>
              <p class="category">{escape(label)} · {escape(game["release"])}</p>
              <h2><a href="{url}">{name}</a></h2>
              <p>{title}</p>
              <a class="text-link" href="{url}">업데이트 자세히 보기 →</a>
            </div>
          </article>''')
        else:
            rows.append(f'''          <article class="community-post">
            <p class="category">{escape(label)}</p>
            <h2>{title}</h2>
            <p>{escape(entry["summary"])}</p>
          </article>''')
    return "\n".join(rows)
