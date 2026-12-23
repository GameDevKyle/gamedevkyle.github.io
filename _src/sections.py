"""Shared HTML for the studio timeline and game-specific privacy documents."""
from datetime import datetime
from html import escape
from itertools import groupby

LABELS = {"privacy": "개인정보처리방침", "account-deletion": "계정 삭제 안내"}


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
