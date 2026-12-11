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
    pieces += ['<div>'+copy(g)+'</div>' for g in groups]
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
