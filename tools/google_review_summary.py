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
    star = 'M12 1.5 15.3 8.3 23 9.4 17.5 14.8 18.8 22.4 12 18.8 5.2 22.4 6.5 14.8 1 9.4 8.7 8.3Z'
    stars = ''.join(f'<path transform="translate({28*i} 0)" d="{star}"/>' for i in range(5))
    fill = 100 * summary['rating'] / 5
    markup = (
        f'<p data-google-summary><a href="{html.escape(MAP)}">'
        f'<strong>{score}<span>/5</span></strong>'
        f'<span class="rating-details"><svg aria-hidden="true" viewBox="0 0 136 24">'
        f'<defs><linearGradient id="rating-gold"><stop offset="{fill}%" stop-color="#eb9c09"/>'
        f'<stop offset="{fill}%" stop-color="#d5cdba"/></linearGradient></defs>'
        f'<g fill="url(#rating-gold)">{stars}</g></svg>'
        f'<b>{count} {noun} w Google</b>'
        f'<small>Stan na <time datetime="{checked.date()}">{label}</time></small></span></a></p>'
    )
    page = output / 'o-longwave/opinie/index.html'
    content = page.read_text()
    if content.count('<p data-google-summary>') != 1:
        raise ValueError('Missing unique Google summary on reviews page')
    if '<div class="rating-panel">' not in content:
        content = re.sub(r'<p data-google-summary>.*?</p>\s*<div class="review-actions">.*?</div>',
                         r'<div class="rating-panel">\g<0></div>', content, count=1, flags=re.S)
    page.write_text(re.sub(r'<p data-google-summary>.*?</p>', lambda _: markup, content, count=1, flags=re.S))
    (output / SNAPSHOT).write_text(json.dumps(summary, ensure_ascii=False) + '\n')
