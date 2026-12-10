"""Add decorative SVGs to social and contact links in published HTML."""
import re
from urllib.parse import urlsplit

SOCIAL_HOSTS = {
    'instagram.com': 'instagram',
    'facebook.com': 'facebook',
    'youtube.com': 'youtube',
    'youtu.be': 'youtube',
}
PATHS = {
    'instagram': '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><path d="M17.5 6.5h.01"/>',
    'facebook': '<path d="M14 21v-8h3l.5-3H14V8c0-1 .4-2 2-2h1V3h-2c-3 0-5 2-5 5v2H7v3h3v8z"/>',
    'youtube': '<rect x="2.5" y="5.5" width="19" height="13" rx="4"/><path d="m10 9 5 3-5 3z"/>',
    'mail': '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m4 7 8 6 8-6"/>',
    'phone': '<path d="m7 3 3 5-2 2a14 14 0 0 0 6 6l2-2 5 3v2a2 2 0 0 1-2 2A16 16 0 0 1 3 5a2 2 0 0 1 2-2z"/>',
}


def symbol(kind):
    return f'<svg class="link-symbol" viewBox="0 0 24 24" aria-hidden="true" focusable="false">{PATHS[kind]}</svg>'


def add_link_icons(text):
    def decorate(match):
        tag, url, label = match.groups()
        if 'class="link-symbol"' in label:
            return match[0]
        if url.startswith(('mailto:', 'tel:')):
            kind = 'mail' if url.startswith('mailto:') else 'phone'
            return tag + '<span class="contact-link-icon">' + symbol(kind) + '</span>' + label + '</a>'
        # Match only these exact hosts, not third-party redirect or share URLs.
        host = urlsplit(url).hostname if url.startswith('https://') else None
        kind = SOCIAL_HOSTS.get(host[4:] if host and host.startswith('www.') else host)
        if not kind:
            return match[0]
        icon = symbol(kind)
        if ' social-icon-only' in tag or 'class="social-icon-only"' in tag:
            return tag + icon + '</a>'
        if re.search(r'<(?:img|picture)\b', label):
            icon = '<span class="social-photo-icon">' + icon + '</span>'
            return tag + label + icon + '</a>'
        return tag + icon + label + '</a>'

    return re.sub(r'(<a\b[^>]*\bhref="([^"]*)"[^>]*>)(.*?)</a>', decorate, text, flags=re.S)
