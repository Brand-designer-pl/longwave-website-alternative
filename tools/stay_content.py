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
STORIES = {
    'home-spot': [
        (0, 'Jak powstał Home Spot', 'Nasza pierwsza surferska baza nad Zatoką Pucką.',
         'Historia bazy', 'places/jastarnia-relaks.webp', 'Strefa odpoczynku w Home Spot Jastarnia'),
        (1, 'Domki i Tiny House', 'Cztery domki z lustrzanymi frontami i jeden Tiny House.',
         'Szczegóły domków', 'places/jastarnia-domek.webp', 'Drewniany domek Home Spot Jastarnia'),
        (2, 'Wspólna kuchnia i strefa odpoczynku', 'Miejsce na śniadanie, kawę i wieczór w dobrym towarzystwie.',
         'Przestrzeń i udogodnienia', 'places/jastarnia-kuchnia.webp', 'Wspólna kuchnia Home Spot Jastarnia'),
    ],
    'home-spot-2': [
        (0, 'Nowy rozdział w Jastarni', 'Druga baza LONGWAVE na kempingu Molo Surf.',
         'Historia bazy', 'places/home-spot-2-front.webp', 'Wizualizacja wejścia do Home Spot 2.0'),
        (2, 'Cztery domki, 24 miejsca', 'Sześć miejsc noclegowych w każdym domku.',
         'Szczegóły domków', 'places/home-spot-2-aerial.webp', 'Wizualizacja układu domków Home Spot 2.0'),
        (3, 'Pod wspólnym dachem', 'Duża wspólna przestrzeń z aneksem kuchennym.',
         'Przestrzeń i udogodnienia', 'places/home-spot-2-lounge.webp', 'Wizualizacja wspólnej strefy Home Spot 2.0'),
    ],
}

TOPICS = {
    'home-spot': {3: ('map', ((3, 8),)), 4: ('people', ((2, 11),)), 5: ('check', ((0, 6),)), 6: ('minus-circle', ((0, 5),))},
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
    is_original = base['id'] == 'home-spot'
    story = []
    for i, title, lead, action, filename, alt in STORIES[base['id']]:
        lists = ((1, 3),) if is_original and i == 1 else ((1, 5),) if not is_original and i == 2 else ()
        copy = rich_copy(base['sections'][i]['paragraphs'], lists)
        story.append(
            f'<article class="stay-story-card" id="stay-story-{i}">{photo(route,filename,alt)}'
            f'<div class="stay-story-copy"><h3>{html.escape(title)}</h3><p>{html.escape(lead)}</p>'
            f'<details><summary>{html.escape(action)}</summary><div>{copy}</div></details></div></article>'
        )

    cta = pill(route, 'Zaplanuj pobyt', booking)
    early = ('<section class="wrap section stay-stories" id="informacje-o-bazie">'
             f'<div class="stay-story-heading" id="dostepnosc"><div><h2>Poznaj {html.escape(base["title"])}</h2>'
             '<p><strong>Kemping Molo Surf</strong>, ul. Rybacka 33, Jastarnia.</p></div>'
             f'{cta}</div><div class="stay-story-grid">'
             + ''.join(story) + '</div></section>')

    topics = ''.join(disclosure(base['sections'][index], icon, ranges)
                     for index, (icon, ranges) in TOPICS[base['id']].items())
    topics += ''.join(disclosure(item, icon) for item, icon in zip(data['shared'], ('board', 'flag')))
    faq = ''.join(disclosure(item, icon) for item, icon in zip(data['faq'], FAQ_ICONS))
    other = next(item for item in data['bases'] if item['id'] != base['id'])
    other_route = 'noclegi/home-spot-2-0' if is_original else 'noclegi/home-spot-jastarnia'
    other_name = 'Home Spot 2.0' if is_original else 'Home Spot Jastarnia'
    links = (
        f'<a class="location-card" href="{rel(route, other_route)}">{photo(route, other["image"], "")}'
        f'<div><h3>{other_name}</h3><p>Kemping Molo Surf, Jastarnia</p></div></a>'
        f'<a class="location-card" href="{rel(route, "noclegi/apartament-hiszpania")}">'
        f'{photo(route, "pages/media-a934c48cc963.webp", "")}'
        '<div><h3>Apartament La Mata</h3><p>Costa Blanca, Hiszpania</p></div></a>'
    )
    end = (
        '<section class="wrap section stay-topics"><h2>Warto wiedzieć przed przyjazdem</h2>'
        f'<div class="stay-topic-list">{topics}</div></section>'
        '<section class="wrap section faq-layout stay-faq" id="pytania">'
        '<div class="faq-intro"><h2 class="camp-faq-title">FAQ</h2><p>Najczęściej zadawane pytania</p>'
        f'{pill(route, "Napisz do nas", "mailto:info@longwaveboards.com")}</div>'
        f'<div class="faq-questions">{faq}</div></section>'
        '<section class="wrap section stay-booking"><div><h2>Zaplanuj pobyt</h2>'
        '<p>Sprawdź dostępne terminy i ceny w systemie rezerwacji.</p></div>'
        f'<div class="actions">{cta}{pill(route,"Zapytaj o pobyt grupowy","mailto:info@longwaveboards.com")}</div></section>'
        '<section class="wrap section location-end stay-other"><h2>Pozostałe miejsca</h2>'
        f'<div class="location-grid">{links}</div></section>'
    )
    return early, end


def install_sections(text, early, end, is_original):
    for marker in ('STAY_STORIES', 'STAY_DETAILS'):
        text = re.sub(rf'<!-- {marker}_START -->.*?<!-- {marker}_END -->', '', text, flags=re.S)
    if is_original:
        # The full FAQ and reservation block replace their shorter legacy versions.
        text = re.sub(r'<section class="wrap section (?:contact|location-copy)" id="(?:pytania|dostepnosc)">.*?</section>', '', text, flags=re.S)
        text = re.sub(r'<section class="wrap section location-end">.*?</section>', '', text, flags=re.S)
    anchor = 'program' if is_original else 'przestrzen'
    text, count = re.subn(
        rf'<section\b[^>]*\bid="{anchor}"[^>]*>',
        lambda m: '<!-- STAY_STORIES_START -->' + early + '<!-- STAY_STORIES_END -->' + m[0],
        text, count=1)
    if count != 1:
        raise ValueError(f'Missing lodging section #{anchor}')
    return text.replace('</main>', '<!-- STAY_DETAILS_START -->' + end + '<!-- STAY_DETAILS_END --></main>', 1)
