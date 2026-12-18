"""Apply the shared FAQ layout to the site's published page templates."""
import re

TOGGLE = ('<svg class="faq-toggle" viewBox="0 0 24 24" aria-hidden="true" focusable="false">'
          '<path d="M5 12h14"/><path class="faq-toggle-vertical" d="M12 5v14"/></svg>')
HEADING = r'<h[23]\b[^>]*>.*?</h[23]>'
DETAILS = r'(?:<details\b[^>]*>.*?</details>\s*)+'
LINK = r'<a\b[^>]*>.*?</a>'


def add_toggle(match):
    label = re.sub(r'<svg\b[^>]*>.*?</svg>', '', match[1], flags=re.S)
    return '<summary><span class="faq-question">' + label + '</span>' + TOGGLE + '</summary>'


def columns(intro, questions, tag='div', attrs=''):
    questions = re.sub(r'<summary>(.*?)</summary>', add_toggle, questions, flags=re.S)
    return (f'<{tag} {attrs}><div class="faq-intro">{intro}</div>'
            f'<div class="faq-questions">{questions}</div></{tag}>')


def camp_heading(heading):
    if heading == '<h2>FAQ – MAJÓWKA NA KATAMARANIE</h2>':
        return '<h2 class="camp-faq-title">FAQ</h2><p>Majówka na katamaranie</p>'
    if heading == '<h2>FAQ – WRZEŚNIOWE REJSY ŻEGLARSKIE</h2>':
        return '<h2 class="camp-faq-title">FAQ</h2><p>Wrześniowe rejsy żeglarskie</p>'
    if heading == '<h2>FAQ – WSZYSTKO, CO CHCESZ WIEDZIEĆ O FESTIWALU LONGWAVE</h2>':
        return '<h2 class="camp-faq-title">FAQ</h2><p>Wszystko, co chcesz wiedzieć o Festiwalu LONGWAVE</p>'
    if heading == '<h2>FAQ — WARTO WIEDZIEĆ</h2>':
        return '<h2 class="camp-faq-title">FAQ</h2><p>Warto wiedzieć</p>'
    match = re.fullmatch(r'<h2>FAQ [–—-] WSZYSTKO, CO CHCESZ WIEDZIEĆ O LONGWAVE ((?:PROGRESS )?CAMP .+)</h2>', heading)
    if not match:
        return heading
    return ('<h2 class="camp-faq-title">FAQ</h2>'
            f'<p>Wszystko, co chcesz wiedzieć o LONGWAVE {match[1]}</p>')


def apply_faq_layout(text, route):
    if 'class="faq-questions"' in text:
        return text
    full_faq = '../' * route.count('/') + 'faq/'

    # Home and the short FAQ on Home Spot Jastarnia already have two columns.
    def contact_section(match):
        if 'faq-item' not in match[3]:
            return match[0]
        intro = match[2] + (match[4] or '')
        return columns(intro, match[3], 'section', match[1].replace(' contact"', ' contact faq-layout"'))

    text = re.sub(r'<section (class="wrap section contact"[^>]*)>\s*<div>(.*?)</div>\s*'
                  rf'<div(?: class="faq")?>({DETAILS})</div>\s*({LINK})?\s*</section>',
                  contact_section, text, flags=re.S)

    # Trip overviews keep their existing link to the full FAQ.
    text = re.sub(rf'<section (class="wrap section overview-section" id="pytania")>({HEADING}(?:<p\b[^>]*>.*?</p>)?)'
                  rf'<div class="overview-faq">\s*({DETAILS})</div>({LINK})</section>',
                  lambda m: columns(m[2] + m[4], m[3], 'section',
                                    m[1].replace('overview-section"', 'overview-section faq-layout"')),
                  text, flags=re.S)

    # Destination pages put the existing CTA inside the FAQ, beneath its title.
    text = re.sub(rf'<section (class="brief-camp-faq"[^>]*)><section class="wrap brief-faq-group">'
                  rf'({HEADING})({DETAILS})</section><div class="wrap">({LINK})</div></section>',
                  lambda m: f'<section {m[1]}>' + columns(camp_heading(m[2]) + m[4], m[3],
                                                          attrs='class="wrap faq-layout"') + '</section>',
                  text, flags=re.S)
    text = re.sub(rf'(<h3>Warto wiedzieć przed rezerwacją</h3>)({DETAILS})((?:{LINK})+)',
                  lambda m: columns(m[1] + m[3], m[2], 'section', 'class="faq-layout stay-faq"'),
                  text, flags=re.S)

    if route == 'faq/':
        def full_page(match):
            groups = match[2].replace('class="wrap brief-faq-group"', 'class="faq-topic"')
            intro = '<h2>Najczęściej zadawane pytania</h2>' + match[1]
            intro += '<a class="pill" href="#kontakt-strony">Porozmawiajmy</a>'
            return columns(intro, groups, 'section', 'class="wrap section faq-layout" id="faq"')

        text = re.sub(r'<section class="wrap brief-intro" id="opis">(.*?)</section><div id="faq">'
                      r'((?:<section class="wrap brief-faq-group">.*?</section>)+)</div>',
                      full_page, text, flags=re.S)
        text = text.replace('<a href="#opis">Poznaj szczegóły</a>', '', 1)

    text = re.sub(rf'<section (class="wrap section support-faq"[^>]*)>({HEADING})({DETAILS})</section>',
                  lambda m: columns(m[2] + f'<a class="pill" href="{full_faq}">Zobacz całe FAQ</a>',
                                    m[3], 'section', m[1].replace('support-faq"', 'faq-layout"')),
                  text, flags=re.S)
    return text
