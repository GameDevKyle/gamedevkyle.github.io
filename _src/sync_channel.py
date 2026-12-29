"""Read the public channel tabs without credentials. Keep the last good tab on errors."""
import json
import re
from pathlib import Path
from urllib.request import Request, urlopen

CHANNEL = 'https://www.youtube.com/@HobinaryStudio/'
FILE = Path(__file__).with_name('channel.json')


def walk(obj):
    if isinstance(obj, dict):
        yield obj
        for value in obj.values():
            yield from walk(value)
    elif isinstance(obj, list):
        for value in obj:
            yield from walk(value)


def text(obj):
    return obj.get('simpleText') or obj.get('content') or ''.join(
        run.get('text', '') for run in obj.get('runs', []))


def entries(data, tab):
    meta = data['metadata']['channelMetadataRenderer']
    if meta['vanityChannelUrl'].rstrip('/').lower().split('/')[-1] != '@hobinarystudio':
        raise ValueError('Different channel')
    if re.fullmatch(r"UC[\w-]{22}", meta.get("externalId", ""), re.ASCII):
        print("Public YouTube channel:", meta["externalId"])
    tabs = data['contents']['twoColumnBrowseResultsRenderer']['tabs']
    available = {row.get('tabRenderer', {}).get('endpoint', {}).get('commandMetadata', {})
                 .get('webCommandMetadata', {}).get('url', '').split('?')[0].split('/')[-1]
                 for row in tabs}
    if tab not in available and available.intersection({'posts', 'shorts', 'videos'}):
        print(f'::notice::No {tab} tab on the public channel')
        return {}
    selected = next(row['tabRenderer'] for row in tabs
                    if row.get('tabRenderer', {}).get('selected'))
    if selected['endpoint']['commandMetadata']['webCommandMetadata']['url'].split('?')[0].split('/')[-1] != tab:
        raise ValueError('Tab unavailable')
    result = {}
    for row in walk(selected['content']):
        if tab == 'posts':
            post = row.get('backstagePostRenderer') or row.get('postRenderer')
            if not post or post.get('authorEndpoint', {}).get('browseEndpoint', {}).get('browseId') != meta['externalId']:
                continue
            item = post['postId']
            title = text(post.get('contentText', {})) or '이미지 또는 설문 게시물'
        elif 'shortsLockupViewModel' in row:
            short = row['shortsLockupViewModel']
            item = next(v['reelWatchEndpoint']['videoId'] for v in walk(short) if 'reelWatchEndpoint' in v)
            title = text(short['overlayMetadata']['primaryText'])
        elif tab == 'videos' and 'lockupViewModel' in row:
            video = row['lockupViewModel']
            if video.get('contentType') != 'LOCKUP_CONTENT_TYPE_VIDEO':
                continue
            item = video['contentId']
            metadata = video['metadata']['lockupMetadataViewModel']
            title = text(metadata['title'])
        elif 'videoRenderer' in row:
            video = row['videoRenderer']
            item, title = video['videoId'], text(video['title'])
        else:
            continue
        if re.fullmatch(r'[\w-]{10,80}', item, re.ASCII) and title.strip():
            result[item] = title.strip()[:2000]
    if not result:
        formats = {key for row in walk(selected['content']) for key in row
                   if re.fullmatch(r'[a-zA-Z]+(?:Renderer|ViewModel)', key)}
        print('Unrecognized tab formats:', ', '.join(sorted(formats)[:18]))
        raise ValueError('No recognized public items')
    return result


def main():
    cache = json.loads(FILE.read_text())
    count = 0
    for tab in ('videos', 'shorts', 'posts'):
        try:
            req = Request(CHANNEL + tab + '?hl=ko', headers={'Accept-Language': 'ko-KR'})
            with urlopen(req, timeout=25) as response:
                html = response.read().decode()
            start = html.split('var ytInitialData = ', 1)[1]
            data, _ = json.JSONDecoder().raw_decode(start)
            items = entries(data, tab)
            if not items:
                continue
            cache[tab] = items
            count += 1
            print(tab, len(cache[tab]))
        except Exception as exc:
            if isinstance(exc, ValueError) and str(exc) in {
                    'Different channel', 'Tab unavailable', 'No recognized public items'}:
                print(tab, str(exc))
            print(f'::warning::{tab} unavailable ({type(exc).__name__}). Keeping cached items.')
    if not count:
        raise SystemExit('No channel tabs available')
    FILE.write_text(json.dumps(cache, ensure_ascii=False, indent=2) + '\n')


if __name__ == '__main__':
    main()
