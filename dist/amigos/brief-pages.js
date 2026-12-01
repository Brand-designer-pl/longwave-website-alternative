(() => {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  const running = new Map();
  // Native details stay fully usable without JavaScript. Rapid clicks reverse the current height.
  document.querySelectorAll('main details').forEach(detail => {
    const summary = detail.querySelector(':scope > summary');
    let expanded = detail.open;
    summary.addEventListener('click', event => {
      if (reduce.matches || !detail.animate) return;
      event.preventDefault();
      const start = detail.getBoundingClientRect().height;
      running.get(detail)?.cancel();
      expanded = !expanded;
      detail.open = true;
      const end = expanded ? detail.scrollHeight : summary.getBoundingClientRect().height;
      detail.style.overflow = 'hidden';
      const animation = detail.animate([{height: start + 'px'}, {height: end + 'px'}], {duration: 360, easing: 'cubic-bezier(.22,1,.36,1)'});
      running.set(detail, animation);
      animation.onfinish = () => { detail.open = expanded; detail.style.overflow = ''; running.delete(detail); };
      animation.oncancel = () => { detail.style.overflow = ''; };
    });
    detail.addEventListener('toggle', () => { if (!running.has(detail)) expanded = detail.open; });
  });
  reduce.addEventListener('change', () => { if (reduce.matches) { for (const animation of running.values()) animation.finish(); } });
  document.querySelectorAll('.brief-gallery').forEach(gallery => {
    const track = gallery.querySelector('.brief-photo-track');
    gallery.querySelector('.brief-gallery-controls').hidden = false;
    gallery.querySelectorAll('button').forEach(button => button.addEventListener('click', () => track.scrollBy({left: track.clientWidth * .8 * (button.hasAttribute('data-gallery-prev') ? -1 : 1), behavior: reduce.matches ? 'auto' : 'smooth'})));
  });
})();
// Keep one visible reel playing and fetch media only when it is close to view.
(() => {
  const reels = [...document.querySelectorAll('[data-reel-src]')];
  if (!reels.length || !('IntersectionObserver' in window)) return;

  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const connection = navigator.connection;
  const ratios = new Map();
  let selected = null;
  let playing = null;

  const load = video => {
    if (!video.hasAttribute('src')) video.src = video.dataset.reelSrc;
  };
  const update = () => {
    const canAutoplay = !document.hidden && !reduced.matches && !connection?.saveData;
    if (playing && (document.hidden || (ratios.get(playing) ?? 0) === 0)) playing.pause();

    const next = canAutoplay ? reels.reduce((best, video) => {
      const ratio = ratios.get(video) ?? 0;
      return ratio >= .6 && (!best || ratio > ratios.get(best)) ? video : best;
    }, null) : null;

    if (!canAutoplay && selected === playing) playing?.pause();
    if (next === selected) return;
    if (selected === playing) selected?.pause();
    selected = next;
    if (!next || (playing && !playing.paused)) return;

    load(next);
    next.muted = true;
    next.play().catch(() => {
      // Autoplay may be blocked by the browser; native controls remain available.
    });
  };

  const nearby = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (entry.isIntersecting) load(entry.target);
    });
  }, {rootMargin:'100px'});
  const inView = new IntersectionObserver(entries => {
    entries.forEach(entry => ratios.set(entry.target, entry.intersectionRatio));
    update();
  }, {threshold:[0, .6, .75, .9, 1]});

  reels.forEach(video => {
    nearby.observe(video);
    inView.observe(video);
    video.addEventListener('play', () => {
      if (document.hidden || (ratios.get(video) ?? 0) === 0) {
        video.pause();
        return;
      }
      if (playing !== video) playing?.pause();
      playing = video;
    });
    video.addEventListener('pause', () => {
      if (playing === video) playing = null;
    });
  });
  document.addEventListener('visibilitychange', update);
  reduced.addEventListener('change', update);
  connection?.addEventListener('change', update);
})();
