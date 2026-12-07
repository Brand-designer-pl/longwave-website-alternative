"""Render public dates used by the all-trips filters."""
from datetime import date
from html import escape as escape
import json

from home_offers import ARROW, link

DESTINATIONS = {
    'lazy': ('Łazy', 'lazy/'),
    'jastarnia': ('Jastarnia', 'jastarnia/'),
    'dabki': ('Dąbki', 'dabki/'),
    'rodos': ('Rodos', 'rodos/'),
    'chorwacja': ('Chorwacja', 'rejsy-chorwacja/'),
}


CATEGORY_LABELS = {
    'camp': 'Obozy',
    'wyjazd rodzinny': 'Wyjazdy rodzinne',
    'event': 'Eventy',
}


def render(terms, today=None):
    today = today or date.today().isoformat()
    terms = sorted(
        (term for term in terms if not term.get('draft') and term['end'] >= today),
        key=lambda term: (term['start'], str(term['offerId']), term['termId']),
    )
    locations = {key: label for key, (label, _) in DESTINATIONS.items()}
    categories = CATEGORY_LABELS.copy()
    offers = {}
    for term in terms:
        offers.setdefault(term['offerId'], []).append(term)

    cards = []
    for offer_terms in offers.values():
        offer = offer_terms[0]
        place = offer['place'].strip()
        place_key = place.casefold()
        location = offer.get('location') or ('chorwacja' if place_key in {'chorwacja', 'croatia'} else 'place:' + place_key)
        locations.setdefault(location, place)
        category_name = offer['category'].strip()
        category_keys = {
            label.casefold(): categories.setdefault(label.casefold(), label)
            for raw in offer.get('categories') or [category_name]
            if (label := raw.strip())
        }
        category = CATEGORY_LABELS.get(category_name.casefold(), category_name)
        category_names = ', '.join(category_keys.values())
        description = offer.get('description')
        summary = f'<p>{escape(description)}</p>' if description else ''
        dates = ''.join(
            f'<li data-trip-start="{escape(term["start"])}" data-trip-end="{escape(term["end"])}">'
            f'<a class="trip-picker-term" href="{link(term)}">'
            f'<strong>{escape(term["dates"])}</strong><span>Przejdź do terminu{ARROW}</span></a></li>'
            for term in offer_terms
        )
        cards.append(
            f'<li class="trip-picker-card" data-trip-place="{escape(location)}" '
            f'data-trip-locality="{escape(locations[location])}" data-trip-category="{escape(category)}" '
            f'data-trip-categories="{escape(json.dumps(list(category_keys), ensure_ascii=False))}">'
            '<details><summary class="trip-picker-card-summary">'
            f'<img src="../../{escape(offer["image"])}" width="720" height="450" alt="" loading="lazy" decoding="async">'
            '<span class="trip-picker-card-copy">'
            f'<small>{escape(category_names)}</small><strong>{escape(offer["title"])}</strong>'
            f'<span>{escape(place)}</span><span data-card-date>{escape(offer["dates"])}</span>'
            f'<span class="trip-picker-card-action">Zobacz terminy {ARROW}</span>'
            '</span></summary>'
            f'<div class="trip-picker-card-details">{summary}<h3>Terminy</h3>'
            f'<ul class="trip-picker-dates">{dates}</ul></div></details></li>'
        )

    options = ''.join(
        f'<option value="{escape(key)}">{escape(label)}</option>'
        for key, label in sorted(locations.items(), key=lambda entry: entry[1].casefold())
    )
    category_options = ''.join(
        f'<option value="{escape(key)}">{escape(label)}</option>'
        for key, label in categories.items()
    )
    return (
        '<form class="trip-picker-filters" data-trip-filters hidden>'
        '<label class="trip-picker-search"><span id="trip-picker-search-label">Szukaj wyjazdu</span>'
        '<input type="search" name="q" aria-labelledby="trip-picker-search-label" placeholder="Np. Jastarnia lub windsurfing"></label>'
        '<label>Miejsce<select name="place"><option value="">Wszystkie miejsca</option>'
        + options + '</select></label>'
        '<label><span id="trip-picker-category">Kategoria</span><select name="category" aria-labelledby="trip-picker-category"><option value="">Wszystkie kategorie</option>'
        + category_options + '</select></label>'
        '<label>Od dnia<input type="date" name="from"></label>'
        '<label>Do dnia<input type="date" name="to"></label>'
        '<label>Sortuj według<select name="sort">'
        '<option value="date">Najbliższy termin</option>'
        '<option value="place">Miejscowość A–Z</option>'
        '<option value="category">Kategoria A–Z</option>'
        '</select></label>'
        '<button type="reset">Wyczyść</button></form>'
        '<p class="trip-picker-status" data-trip-status role="status" hidden></p>'
        '<p class="trip-picker-empty" data-trip-empty' + (' hidden' if cards else '') + '>'
        'Brak opublikowanych terminów w tym wyborze.</p>'
        '<ul class="trip-picker-grid" aria-label="Oferty wyjazdów">' + ''.join(cards) + '</ul>'
        '<dialog class="trip-picker-dialog" aria-labelledby="trip-picker-dialog-title">'
        '<form method="dialog" class="trip-picker-dialog-bar"><button type="submit" autofocus>Zamknij</button></form>'
        '<div class="trip-picker-dialog-content"></div></dialog>'
    )
