const filters = document.querySelector('[data-trip-filters]');
if (filters) {
  const place = filters.elements.namedItem('place');
  const category = filters.elements.namedItem('category');
  const from = filters.elements.namedItem('from');
  const to = filters.elements.namedItem('to');
  const sort = filters.elements.namedItem('sort');
  const terms = [...document.querySelectorAll('[data-trip-place]')];
  const list = document.querySelector('.trip-picker-terms');
  const categoriesByTerm = new Map(terms.map(term => [term, JSON.parse(term.dataset.tripCategories)]));
  const collator = new Intl.Collator('pl', {sensitivity: 'base'});
  const sortFields = {place: 'tripLocality', category: 'tripCategory'};
  let order = 'date';

  function reorderTrips() {
    if (sort.value === order) return;
    order = sort.value;
    const field = sortFields[order];
    const sorted = terms.slice();
    if (field) {
      sorted.sort((a, b) => collator.compare(a.dataset[field], b.dataset[field]) ||
        a.dataset.tripStart.localeCompare(b.dataset.tripStart));
    }
    list.append(...sorted);
  }

  const status = document.querySelector('[data-trip-status]');
  const empty = document.querySelector('[data-trip-empty]');

  function updateTrips() {
    reorderTrips();
    const invalid = from.value && to.value && from.value > to.value;
    to.setAttribute('aria-invalid', String(Boolean(invalid)));
    let count = 0;
    for (const term of terms) {
      const match = !invalid &&
        (!place.value || term.dataset.tripPlace === place.value) &&
        (!category.value || categoriesByTerm.get(term).includes(category.value)) &&
        (!from.value || term.dataset.tripEnd >= from.value) &&
        (!to.value || term.dataset.tripStart <= to.value);
      term.hidden = !match;
      count += Number(Boolean(match));
    }
    empty.hidden = Boolean(invalid || count);
    status.textContent = invalid ? 'Data końcowa nie może być wcześniejsza od początkowej.' :
      count ? 'Liczba terminów: ' + count : '';
  }

  filters.addEventListener('submit', event => event.preventDefault());
  filters.addEventListener('input', updateTrips);
  filters.addEventListener('reset', () => requestAnimationFrame(updateTrips));
  window.addEventListener('pageshow', updateTrips);
  filters.hidden = false;
  status.hidden = false;
  updateTrips();
}
