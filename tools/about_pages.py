"""Layouts for the three editorial pages in the O LONGWAVE menu."""
from menu_pages import E, image, copy, button, gallery, LIB

ROUTES = {'o-longwave', 'o-longwave/club', 'o-longwave/program-liderski'}


def photo(page, key, *, lead=False, caption=False):
    label = LIB.get(key, {}).get('alt', '')
    legend = f'<figcaption>{E(label)}</figcaption>' if caption and label else ''
    return f'<figure>{image(page["route"], key, lead)}{legend}</figure>'


def chapter(section, blocks=None):
    text = copy(section['blocks'] if blocks is None else blocks)
    return f'<div class="about-copy"><h2>{E(section["title"])}</h2>{text}</div>'


def album(page, used):
    keys = [k for k in page['gallery'] if k not in used]
    return gallery(page['route'], keys, page.get('galleryLabel', '#longwavefamilyvibes'))


def history(p):
    start, backstage, camps, work, today = p['sections']
    route = p['route']
    return ''.join([
        '<article class="about-page history"><header class="about-split wrap" id="opis"><div>',
        '<h1>Nasza historia</h1>', chapter(start, start['blocks'][:1]), '</div>',
        photo(p, start['image'], lead=True), '</header>',
        '<section class="about-reading">', copy(start['blocks'][1:]), copy(p['intro'][1:]), '</section>',
        '<section class="about-band"><div class="wrap">', chapter(backstage),
        '<div class="about-pair">', photo(p, backstage['image'], caption=True),
        photo(p, p['hero'], caption=True), '</div></div></section>',
        '<section class="about-reading">', chapter(camps), '</section>',
        '<div class="about-wide wrap">', photo(p, camps['image']), '</div>',
        '<section class="about-reading">', chapter(work), '</section>',
        album(p, set()), '<section class="about-ending about-split wrap">',
        photo(p, today['image']), '<div>', chapter(today),
        button(route, 'Poznaj ekipę', 'o-longwave/ekipa/'), '</div></section></article>'
    ])


def community(p):
    intro, belonging, generations, growth, after, thanks = p['sections']
    opening = p['gallery'][:2]
    pieces = ['<article class="about-page album"><header class="wrap" id="opis"><h1>LONGWAVE Community</h1>',
              copy(p['intro'][:1]), '<div class="album-cover">', photo(p, p['hero'], lead=True),
              photo(p, opening[0]), photo(p, opening[1]), '</div></header>',
              '<div class="about-reading">', copy(p['intro'][1:]), '</div>']
    for section in (intro, belonging):
        pieces += ['<section class="album-note wrap">', photo(p, section['image']), chapter(section), '</section>']
    pieces += ['<section class="album-panorama wrap">', photo(p, generations['image']),
               chapter(generations), '</section><section class="about-band"><div class="wrap">',
               chapter(growth), '<div class="about-pair">', photo(p, growth['image']),
               photo(p, p['gallery'][2]), '</div></div></section>',
               '<section class="album-note wrap">', photo(p, after['image']), chapter(after), '</section>',
               album(p, set(p['gallery'][:3])), '<section class="about-ending about-split wrap">',
               photo(p, thanks['image']), '<div>', chapter(thanks),
               button(p['route'], 'Poznaj Festiwal LONGWAVE', 'wyjazdy/festiwal-longwave/'),
               '</div></section></article>']
    return ''.join(pieces)



SKILL_ICONS = {
    'KOMUNIKACJA': '<path d="M3 4h13v9H8l-4 3v-3H3z M9 16v2h7l4 3v-3h1V9h-2"/>',
    'SAMODZIELNOŚĆ': '<circle cx="12" cy="12" r="9"/><path d="m16 8-2.5 5.5L8 16l2.5-5.5z"/>',
    'ODPOWIEDZIALNOŚĆ': '<path d="m12 2 8 3v6c0 5-4 8.5-8 11-4-2.5-8-6-8-11V5z M8.5 11.5l2.5 2.5 4.5-5"/>',
    'KREATYWNOŚĆ': '<path d="M9 16c0-3-3.5-3.5-3.5-7.5a6.5 6.5 0 1 1 13 0c0 4-3.5 4.5-3.5 7.5z M9 19h6m-5 3h4m-2-6v-5l-2-2m2 2 2-2"/>',
    'ORGANIZACJA CZASU': '<circle cx="12" cy="13.5" r="8"/><path d="M12 5.5V2m-3 0h6m3 5.5 2-2M12 9v5l3 2"/>',
    'EMPATIA I PRACA W ZESPOLE': '<path d="M12 11 8.8 7.8C5.7 4.6 9.5 1.5 12 4.5c2.5-3 6.3.1 3.2 3.3z M2 11v5l5 5h3v-4l-4-4a1.4 1.4 0 0 0-2 2l2 2m16-6v5l-5 5h-3v-4l4-4a1.4 1.4 0 0 1 2 2l-2 2"/>',
}


def skill_card(blocks):
    title = blocks[0]['text']
    icon = SKILL_ICONS[' '.join(title.upper().split())]
    svg = f'<svg class="leader-skill-icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false">{icon}</svg>'
    return f'<div><h3>{svg}<span>{E(title)}</span></h3>{copy(blocks[1:])}</div>'


def leader(p):
    next_step, path, duties, audience, skills, who, why, join, closing = p['sections']
    groups = []
    for block in skills['blocks'][1:]:
        if block['type'] == 'h3':
            groups.append([])
        groups[-1].append(block)
    pieces = ['<article class="about-page leader"><header class="about-split wrap" id="opis"><div>',
              '<p class="kicker">Program liderski</p><h1>', E(p['title']), '</h1><h2>Dla kogo?</h2>',
              copy(audience['blocks'][:2]), '<a class="pill" href="#jak-dolaczyc">Jak dołączyć?</a></div>',
              photo(p, p['hero'], lead=True), '</header><section class="about-split wrap">',
              chapter(duties), photo(p, duties['image']), '</section><section class="about-band"><div class="wrap">',
              '<h2>', E(skills['title']), '</h2>', copy(skills['blocks'][:1]), '<div class="leader-skills">']
    pieces += [skill_card(group) for group in groups]
    pieces += ['</div></div></section><section class="about-reading"><h2>Twoja droga w LONGWAVE</h2>']
    for section, blocks in [(next_step, p['intro'][1:]+next_step['blocks']), (path, path['blocks']),
                            (audience, audience['blocks'][2:]), (who, who['blocks']), (why, why['blocks'])]:
        pieces += ['<details><summary>', E(section['title'] if section is not path else 'Etapy programu'),
                   '</summary><div>', copy(blocks), '</div></details>']
    pieces += ['</section>', album(p, {p['hero'], duties['image']}),
               '<section class="about-reading">', chapter(closing), '</section>',
               '<section class="leader-apply" id="jak-dolaczyc"><div class="wrap">',
               chapter(join), button(p['route'], 'Porozmawiajmy', 'kontakt/'), '</div></section></article>']
    return ''.join(pieces)


def render(p):
    return {'o-longwave': history, 'o-longwave/club': community,
            'o-longwave/program-liderski': leader}[p['route']](p)
