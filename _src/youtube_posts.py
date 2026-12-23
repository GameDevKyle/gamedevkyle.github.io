"""Optional build-time import for Google Cloud projects allowed to use posts.list."""
import json
import os
import re
from datetime import datetime, timedelta, timezone
from html import escape
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

FEED = Path(__file__).with_name("posts.json")
KOREA = timezone(timedelta(hours=9))


def request_items(resource, **params):
    url = "https://youtube.googleapis.com/youtube/v3/" + resource + "?" + urlencode(params)
    request = Request(url, headers={"X-Goog-Api-Key": os.environ["YOUTUBE_API_KEY"]})
    with urlopen(request, timeout=15) as response:
        return json.load(response)["items"]


def public_posts():
    channel, = request_items("channels", part="id", forHandle="@HobinaryStudio")
    channel_id = channel["id"]
    posts = request_items("posts", part="id,snippet,status", channelId=channel_id, maxResults=10)
    result = []
    for post in posts:
        status, snippet = post["status"], post["snippet"]
        if (snippet["channelId"] != channel_id or status.get("publishingStatus") != "published"
                or status.get("archiveState") == "archived"):
            continue
        result.append({"id": post["id"], "published": snippet["publishTime"],
                       "text": snippet.get("textDisplay", "")})
    return result


def board(posts):
    def timestamp(item):
        return datetime.fromisoformat(item["published"].replace("Z", "+00:00")).astimezone(KOREA)

    rows = []
    for post in sorted(posts, key=timestamp, reverse=True):
        if not re.fullmatch("[a-zA-Z0-9_-]+", post["id"]):
            raise ValueError("Invalid YouTube post ID")
        day = timestamp(post).date()
        text = escape(post["text"].strip() or "유튜브에서 이미지 게시물을 확인하세요.")
        rows.append(f'''          <article class="community-post">
            <p class="category">YouTube · <time datetime="{day}">{day:%Y.%m.%d}</time></p>
            <p class="excerpt">{text}</p>
            <a class="text-link" target="_blank" rel="noopener" href="https://www.youtube.com/post/{post['id']}">유튜브 원문 보기 <svg aria-hidden="true"><use href="#out"/></svg></a>
          </article>''')
    return "\n".join(rows)


if __name__ == "__main__":
    if not os.getenv("YOUTUBE_API_KEY"):
        raise SystemExit("Set YOUTUBE_API_KEY for a project with YouTube posts.list access.")
    items = public_posts()
    board(items)  # Validate before replacing the current public feed.
    FEED.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
