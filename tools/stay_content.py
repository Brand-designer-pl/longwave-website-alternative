"""Presentation of the approved Jastarnia lodging copy and photos."""
import html
import re

# Outlined symbols use the same coordinate system as the site's existing SVGs.
ICONS = {
    'home': 'M3 11 12 3l9 8v10H3zM9 21v-7h6v7',
    'map': 'M3 6l6-3 6 3 6-3v15l-6 3-6-3-6 3zm6-3v15m6-12v15',
    'pin': 'M19 10c0 5-7 11-7 11s-7-6-7-11a7 7 0 1 1 14 0ZM15 10a3 3 0 1 1-6 0 3 3 0 0 1 6 0Z',
    'people': 'M15 7a3 3 0 1 1-6 0 3 3 0 0 1 6 0ZM5 20v-2a7 7 0 0 1 14 0v2M4 13a3 3 0 0 0-2 3m18-3a3 3 0 0 1 2 3',
    'check': 'm4 12 5 5L20 6',
    'minus-circle': 'M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0Zm-13 0h8',
    'info': 'M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0ZM12 11v6m0-10h.01',
    'board': 'M5 19C2 16 11 4 19 3c-1 8-8 17-11 17H4m5-5 5-5',
    'flag': 'M5 22V3m0 1c6-4 9 4 15 0v10c-6 4-9-4-15 0',
    'sun': 'M16 12a4 4 0 1 1-8 0 4 4 0 0 1 8 0ZM12 2v3m0 14v3M2 12h3m14 0h3M5 5l2 2m10 10 2 2M5 19l2-2M17 7l2-2',
    'calendar': 'M4 5h16v16H4zm0 5h16M8 3v4m8-4v4m-7 8h6',
    'compare': 'M3 5h7v14H3zm11 0h7v14h-7z',
    'shower': 'M4 20V7a4 4 0 0 1 8 0v1m-4 3a4 4 0 0 1 8 0Zm1 3v2m3-2v3m3-3v2m-6 3v1m6-1v1',
    'kitchen': 'M4 11h16l-2 9H6zm-2 0h2m16 0h2M8 7c2-1 1-2 0-3m4 3c2-1 1-2 0-3m4 3c2-1 1-2 0-3',
    'family': 'M7 8a3 3 0 1 1 6 0 3 3 0 0 1-6 0Zm9 4a2 2 0 1 1 4 0 2 2 0 0 1-4 0ZM3 20v-3a7 7 0 0 1 14 0v3m2-4c2 0 3 2 3 4',
    'wave': 'M2 11c4-5 6 5 10 0s6 5 10 0M2 17c4-5 6 5 10 0s6 5 10 0',
    'volume': 'M3 9h4l5-4v14l-5-4H3zm13 0c2 2 2 4 0 6m2-9c4 3 4 9 0 12',
    'ticket': 'M3 7h18v4a2 2 0 0 0 0 4v2H3v-2a2 2 0 0 0 0-4zm11 2v2m0 2v2',
    'group': 'M10 7a3 3 0 1 1-6 0 3 3 0 0 1 6 0Zm10 0a3 3 0 1 1-6 0 3 3 0 0 1 6 0ZM2 20v-2a5 5 0 0 1 10 0v2m2-3a4 4 0 0 1 8 1v2',
    'clock': 'M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0ZM12 6v6l4 2',
    'search': 'M15 10a5 5 0 1 1-10 0 5 5 0 0 1 10 0Zm-1 4 6 6',
}

# Home Spot 2.0 uses the supplied architectural visualisations.
TOPICS = {
    'home-spot': {4: ('people', ((2, 11),)), 5: ('check', ((0, 6),)), 6: ('minus-circle', ((0, 5),))},
    'home-spot-2': {
        1: ('home', ()), 4: ('map', ()), 5: ('people', ((2, 8),)), 6: ('info', ((2, 6),)),
        7: ('check', ((0, 5),)), 8: ('minus-circle', ((0, 5),)), 9: ('sun', ()), 10: ('calendar', ()),
    },
}
FAQ_ICONS = ('pin', 'compare', 'shower', 'kitchen', 'family', 'wave', 'volume', 'ticket', 'group', 'clock', 'search')


def rich_copy(paragraphs, list_ranges=()):
    chunks = []
    pos = 0
    starts = dict(list_ranges)
    while pos < len(paragraphs):
        if pos in starts:
            end = starts[pos]
            chunks.append('<ul>' + ''.join('<li>' + html.escape(p) + '</li>' for p in paragraphs[pos:end]) + '</ul>')
            pos = end
        else:
            text = html.escape(paragraphs[pos])
            if pos == 0:
                first, space, rest = text.partition('. ')
                if space:
                    text = f'<strong>{first}.</strong> {rest}'
                elif len(text) <= 165:
                    text = f'<strong>{text}</strong>'
            chunks.append(f'<p>{text}</p>')
            pos += 1
    return ''.join(chunks)


def disclosure(item, symbol, list_ranges=()):
    icon = f'<svg class="stay-topic-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="{ICONS[symbol]}"/></svg>'
    title = html.escape(item['title'])
    return (f'<details><summary>{icon}<span class="stay-topic-label">{title}</span></summary>'
            f'<div class="stay-topic-copy">{rich_copy(item["paragraphs"], list_ranges)}</div></details>')


def render_base(route, base, data, photo, pill, rel, booking):
    topics = ''.join(disclosure(base['sections'][index], icon, ranges)
                     for index, (icon, ranges) in TOPICS[base['id']].items())
    topics += ''.join(disclosure(item, icon) for item, icon in zip(data['shared'], ('board', 'flag')))
    faq = ''.join(disclosure(item, icon) for item, icon in zip(data['faq'], FAQ_ICONS))
    end = (
        '<section class="wrap section stay-topics"><h2>Warto wiedzieć przed przyjazdem</h2>'
        f'<div class="stay-topic-list">{topics}</div></section>'
        '<section class="wrap section faq-layout stay-faq" id="pytania">'
        '<div class="faq-intro"><h2 class="camp-faq-title">FAQ</h2><p>Najczęściej zadawane pytania</p>'
        f'{pill(route, "Napisz do nas", "mailto:info@longwaveboards.com")}</div>'
        f'<div class="faq-questions">{faq}</div></section>'
    )
    return '', end


def install_sections(text, early, end, is_original):
    marker = '<!-- HOME_SPOT_FAQ -->'
    if text.count(marker) != 1:
        raise ValueError('Missing or duplicated HOME_SPOT_FAQ marker')
    text = re.sub(r'<!-- STAY_DETAILS_START -->.*?<!-- STAY_DETAILS_END -->', '', text, flags=re.S)
    return text.replace(marker, '<!-- STAY_DETAILS_START -->' + end + '<!-- STAY_DETAILS_END -->' + marker)
