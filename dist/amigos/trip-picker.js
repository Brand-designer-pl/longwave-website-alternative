const filters = document.querySelector('[data-trip-filters]');
if (filters) {
  const place = filters.elements.namedItem('place');
  const from = filters.elements.namedItem('from');
  const to = filters.elements.namedItem('to');
  const terms = [...document.querySelectorAll('[data-trip-place]')];
  const status = document.querySelector('[data-trip-status]');
  const empty = document.querySelector('[data-trip-empty]');

  function updateTrips() {
    const invalid = from.value && to.value && from.value > to.value;
    to.setAttribute('aria-invalid', String(Boolean(invalid)));
    let count = 0;
    for (const term of terms) {
      const match = !invalid &&
        (!place.value || term.dataset.tripPlace === place.value) &&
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
