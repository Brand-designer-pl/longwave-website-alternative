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
    rows = []
    for term in terms:
        place = term['place'].strip()
        place_key = place.casefold()
        location = term.get('location') or ('chorwacja' if place_key in {'chorwacja', 'croatia'} else 'place:' + place_key)
        locations.setdefault(location, place)
        category_name = term['category'].strip()
        category_keys = {
            label.casefold(): categories.setdefault(label.casefold(), label)
            for raw in term.get('categories') or [category_name]
            if (label := raw.strip())
        }
        category = CATEGORY_LABELS.get(category_name.casefold(), category_name)
        category_names = ', '.join(category_keys.values())
        rows.append(
            f'<li data-trip-place="{escape(location)}" data-trip-start="{escape(term["start"])}" '
            f'data-trip-end="{escape(term["end"])}" data-trip-locality="{escape(locations[location])}" '
            f'data-trip-category="{escape(category)}" data-trip-categories="{escape(json.dumps(list(category_keys), ensure_ascii=False))}"><a class="trip-picker-term" href="{link(term)}">'
            f'<span><strong>{escape(term["title"])}</strong><small>{escape(place)} · {escape(category_names)}</small></span>'
            f'<span class="trip-picker-date">{escape(term["dates"])}</span>'
            f'<span class="trip-picker-action">Zobacz w aplikacji{ARROW}</span></a></li>'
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
        '<p class="trip-picker-empty" data-trip-empty' + (' hidden' if rows else '') + '>'
        'Brak opublikowanych terminów w tym wyborze.</p>'
        '<ul class="trip-picker-terms" aria-label="Terminy wyjazdów">' + ''.join(rows) + '</ul>'
    )
