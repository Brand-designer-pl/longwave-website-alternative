"""Refresh the static review summary when publishing the Pages site."""
from datetime import datetime
import html
import json
import re
from urllib.request import urlopen
from zoneinfo import ZoneInfo

CID = '13122478712975241795'
MAP = f'https://www.google.com/maps?cid={CID}&hl=pl'
EMBED = f'https://maps.google.com/maps?cid={CID}&hl=pl&output=embed'
SNAPSHOT = 'google-review-summary.json'
MONTHS = 'stycznia lutego marca kwietnia maja czerwca lipca sierpnia września października listopada grudnia'.split()


def read_summary(page):
    # The embed pairs the localized review count with the rating of the named place.
    pattern = (r'"' + CID + r'"\s*\]\s*,\s*"LONGWAVE"\s*,\s*null\s*,\s*'
               r'([1-5](?:\.\d+)?)\s*,\s*"Opinie:\s*([\d\s\u00a0\u202f]+)"')
    match = re.search(pattern, page)
    if not match:
        raise ValueError('Missing rating or review count for the LONGWAVE profile')
    rating = float(match[1])
    count = int(''.join(match[2].split()))
    if not 1 <= rating <= 5 or count < 1:
        raise ValueError('Invalid Google review summary')
    return dict(cid=CID, rating=rating, count=count,
                checkedAt=datetime.now(ZoneInfo('Europe/Warsaw')).isoformat(timespec='seconds'))


def fetch(url):
    with urlopen(url, timeout=15) as response:
        return response.read().decode('utf-8')


def refresh(output, base):
    try:
        summary = read_summary(fetch(EMBED))
    except (OSError, ValueError) as error:
        print(f'Google summary unavailable ({error}); retaining last publication.')
        summary = json.loads(fetch(base + SNAPSHOT))
    if summary['cid'] != CID or not 1 <= summary['rating'] <= 5 or type(summary['count']) is not int or summary['count'] < 1:
        raise ValueError('Invalid saved review summary')
    checked = datetime.fromisoformat(summary['checkedAt'])
    count = summary['count']
    noun = 'opinia' if count == 1 else 'opinie' if count % 10 in (2, 3, 4) and count % 100 not in (12, 13, 14) else 'opinii'
    score = f"{summary['rating']:.1f}".replace('.', ',')
    label = f'{checked.day} {MONTHS[checked.month - 1]} {checked.year}'
    markup = (f'<p data-google-summary><strong><a href="{html.escape(MAP)}">{score}/5 w Google · {count} {noun}</a>'
              f'</strong><br><small>Stan na <time datetime="{checked.date()}">{label}</time></small></p>')
    page = output / 'o-longwave/opinie/index.html'
    content = page.read_text()
    if content.count('<p data-google-summary>') != 1:
        raise ValueError('Missing unique Google summary on reviews page')
    page.write_text(re.sub(r'<p data-google-summary>.*?</p>', lambda _: markup, content, count=1, flags=re.S))
    (output / SNAPSHOT).write_text(json.dumps(summary, ensure_ascii=False) + '\n')
