const filters = document.querySelector('[data-trip-filters]');
if (filters) {
  const {q, place, category, from, to, sort} = filters.elements;
  const grid = document.querySelector('.trip-picker-grid');
  const normalizeSearch = value => value.toLocaleLowerCase('pl').normalize('NFD')
    .replace(/\p{M}/gu, '').replace(/ł/g, 'l').replace(/[^\p{L}\p{N}]+/gu, ' ').trim();
  const offers = [...grid.children].map(card => ({
    search: normalizeSearch([
      card.querySelector('.trip-picker-card-copy small').textContent,
      card.querySelector('.trip-picker-card-copy strong').textContent,
      card.dataset.tripLocality,
      card.querySelector('.trip-picker-card-details p')?.textContent || '',
    ].join(' ')),
    card,
    categories: JSON.parse(card.dataset.tripCategories),
    dates: [...card.querySelectorAll('[data-trip-start]')],
    nextDate: card.querySelector('[data-card-date]'),
  }));
  const status = document.querySelector('[data-trip-status]');
  const empty = document.querySelector('[data-trip-empty]');
  const collator = new Intl.Collator('pl', {sensitivity: 'base'});
  const sortFields = {place: 'tripLocality', category: 'tripCategory'};

  function updateTrips() {
    const invalid = from.value && to.value && from.value > to.value;
    to.setAttribute('aria-invalid', String(Boolean(invalid)));
    const visible = [];
    const query = normalizeSearch(q.value);
    for (const offer of offers) {
      const {card, categories, dates, nextDate, search} = offer;
      const matchesOffer = !invalid &&
        (!query || search.startsWith(query) || search.includes(' ' + query)) &&
        (!place.value || card.dataset.tripPlace === place.value) &&
        (!category.value || categories.includes(category.value));
      let firstDate = '';
      for (const term of dates) {
        const match = matchesOffer &&
          (!from.value || term.dataset.tripEnd >= from.value) &&
          (!to.value || term.dataset.tripStart <= to.value);
        term.hidden = !match;
        if (match && !firstDate) {
          firstDate = term.dataset.tripStart;
          nextDate.textContent = term.querySelector('strong').textContent;
        }
      }
      card.hidden = !firstDate;
      if (firstDate) visible.push({card, firstDate});
    }
    const field = sortFields[sort.value];
    visible.sort((a, b) => (field ? collator.compare(a.card.dataset[field], b.card.dataset[field]) : 0) ||
      a.firstDate.localeCompare(b.firstDate));
    visible.forEach(({card}, index) => {
      const current = grid.children[index];
      if (current !== card) grid.insertBefore(card, current);
    });

    empty.hidden = Boolean(invalid || visible.length);
    status.textContent = invalid ? 'Data końcowa nie może być wcześniejsza od początkowej.' :
      visible.length ? 'Liczba wyjazdów: ' + visible.length : '';
  }

  filters.addEventListener('submit', event => event.preventDefault());
  filters.addEventListener('input', updateTrips);
  filters.addEventListener('reset', () => requestAnimationFrame(updateTrips));
  window.addEventListener('pageshow', updateTrips);
  filters.hidden = false;
  status.hidden = false;
  updateTrips();
}

const tripDialog = document.querySelector('.trip-picker-dialog');
if (tripDialog && typeof tripDialog.showModal === 'function') {
  const content = tripDialog.querySelector('.trip-picker-dialog-content');
  let opener = null;

  document.querySelectorAll('.trip-picker-card-summary').forEach(summary => {
    summary.setAttribute('aria-haspopup', 'dialog');
    summary.addEventListener('click', event => {
      event.preventDefault();
      opener = summary;
      const image = summary.querySelector('img').cloneNode();
      image.loading = 'eager';

      const title = document.createElement('h2');
      title.id = 'trip-picker-dialog-title';
      title.textContent = summary.querySelector('strong').textContent;

      const details = summary.nextElementSibling.cloneNode(true);
      details.querySelectorAll('[data-trip-start][hidden]').forEach(term => term.remove());
      content.replaceChildren(image, title, details);
      tripDialog.showModal();
      tripDialog.scrollTop = 0;
    });
  });

  tripDialog.addEventListener('close', () => {
    opener?.focus({preventScroll: true});
    opener = null;
  });
}
