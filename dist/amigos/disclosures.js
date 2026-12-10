(() => {
  const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
  const active = new Map();

  document.querySelectorAll('details[data-disclosure]').forEach(detail => {
    const summary = detail.querySelector(':scope > summary');

    summary.addEventListener('click', event => {
      if (event.defaultPrevented || event.target.closest('a,button,input,select,textarea')
          || reducedMotion.matches || typeof detail.animate !== 'function') return;
      event.preventDefault();

      const previous = active.get(detail);
      const shouldOpen = !(previous?.shouldOpen ?? detail.open);
      const start = detail.getBoundingClientRect().height;
      previous?.animation.cancel();

      detail.open = shouldOpen;
      const end = detail.getBoundingClientRect().height;
      detail.open = true;
      detail.toggleAttribute('data-disclosure-closing', !shouldOpen);
      detail.style.overflow = 'clip';
      const animation = detail.animate(
        [{height: start + 'px'}, {height: end + 'px'}],
        {duration: 300, easing: 'cubic-bezier(.25,.65,.3,1)', fill: 'forwards'}
      );
      active.set(detail, {animation, shouldOpen});
      animation.onfinish = () => {
        detail.open = shouldOpen;
        detail.style.removeProperty('overflow');
        detail.removeAttribute('data-disclosure-closing');
        active.delete(detail);
        animation.cancel();
      };
    });
  });
  reducedMotion.addEventListener('change', () => {
    if (reducedMotion.matches) for (const {animation} of active.values()) animation.finish();
  });
})();
