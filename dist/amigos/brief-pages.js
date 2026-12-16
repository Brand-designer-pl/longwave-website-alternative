(() => {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  document.querySelectorAll('.brief-gallery').forEach(gallery => {
    const track = gallery.querySelector('.brief-photo-track');
    const controls = gallery.querySelector('.brief-gallery-controls');
    const sync = () => {
      const scrollable = track.scrollWidth > track.clientWidth + 1;
      controls.hidden = !scrollable;
      track.tabIndex = scrollable ? 0 : -1;
    };
    sync();
    if ('ResizeObserver' in window) {
      const observer = new ResizeObserver(sync);
      observer.observe(track);
      for (const card of track.children) observer.observe(card);
    } else {
      window.addEventListener('resize', sync);
    }
    gallery.querySelectorAll('button').forEach(button => button.addEventListener('click', () => track.scrollBy({left: track.clientWidth * .8 * (button.hasAttribute('data-gallery-prev') ? -1 : 1), behavior: reduce.matches ? 'auto' : 'smooth'})));
  });
})();
// Each carousel runs independently, including future destination pages.
document.querySelectorAll('.brief-reel-track').forEach(track => {
  const videos = [...track.querySelectorAll('video[data-reel-src]')];
  if (videos.length) initCampStrip(track, videos);
});

function initCampStrip(track, videos) {
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const menu = document.querySelector('#fullscreen-menu');
  const controls = document.createElement('div');
  controls.className = 'camp-strip-controls';
  controls.innerHTML = `
    <button aria-label="Poprzednia rolka"><svg aria-hidden="true" viewBox="0 0 24 24"><path d="M19 12C15 11 10 13 4 12M10 5C8 8 6 10 4 12C6 14 8 16 10 19"/></svg></button>
    <span></span>
    <button aria-label="Następna rolka"><svg aria-hidden="true" viewBox="0 0 24 24"><path d="M4 12C8 11 14 13 20 12M14 5C16 8 18 10 20 12C18 14 16 16 14 19"/></svg></button>`;
  const [prev, status, next] = controls.children;
  let visible = false, held = false, touching = false, timer, frame, last, position;
  const scrollEnabled = () => !reduced.matches && !navigator.connection?.saveData;
  const active = () => !document.hidden && !menu?.open;
  const step = () => videos.length > 1 ? videos[1].offsetLeft - videos[0].offsetLeft : track.clientWidth;
  const end = () => track.scrollWidth - track.clientWidth;
  function count() {
    controls.style.display = end() <= 1 ? 'none' : '';
    prev.disabled = track.scrollLeft < 2;
    next.disabled = track.scrollLeft >= end() - 2;
    const index = next.disabled ? videos.length : Math.round(track.scrollLeft / step()) + 1;
    const text = index + ' / ' + videos.length;
    if (status.textContent !== text) status.textContent = text;
  }
  function tick(now) {
    if (last) {
      position += Math.min(now - last, 80) * .025;
      if (position >= end()) position = 0;
      track.scrollLeft = position;
    }
    last = now;
    frame = requestAnimationFrame(tick);
  }
  function run() {
    cancelAnimationFrame(frame);
    position = track.scrollLeft;
    last = 0;
    if (scrollEnabled() && active() && visible && !held && end() > 0) frame = requestAnimationFrame(tick);
  }
  function hold() {
    held = true;
    clearTimeout(timer);
    cancelAnimationFrame(frame);
    if (!touching) timer = setTimeout(() => { held = false; run(); }, 1200);
  }
  function update() {
    const playing = visible && active();
    videos.forEach(v => {
      v.muted = true;
      if (!playing) v.pause();
      else if (v.paused) {
        if (!v.hasAttribute('src')) v.src = v.dataset.reelSrc;
        v.play().catch(() => {});
      }
    });
    run();
  }
  if ('IntersectionObserver' in window) new IntersectionObserver(entries => {
    visible = entries[entries.length - 1].isIntersecting;
    update();
  }).observe(track);
  else visible = true;
  // A gesture can unlock muted playback on browsers with autoplay restrictions.
  track.parentElement.addEventListener('pointerup', update);
  function go(dir) {
    hold();
    track.scrollBy({left:dir * step(), behavior:reduced.matches ? 'instant' : 'smooth'});
  }
  prev.onclick = () => go(-1);
  next.onclick = () => go(1);
  track.addEventListener('keydown', e => {
    if (['ArrowLeft','ArrowRight'].includes(e.key)) { e.preventDefault(); go(e.key === 'ArrowLeft' ? -1 : 1); }
  });
  track.addEventListener('wheel', e => { if (e.deltaX || e.shiftKey) hold(); }, {passive:true});
  track.addEventListener('touchstart', () => { touching = true; hold(); }, {passive:true});
  for (const name of ['touchend','touchcancel']) track.addEventListener(name, () => { touching = false; hold(); }, {passive:true});
  track.addEventListener('scroll', () => { count(); if (held) hold(); }, {passive:true});
  if ('ResizeObserver' in window) new ResizeObserver(() => { count(); run(); }).observe(track);
  document.addEventListener('visibilitychange', update);
  if (menu) new MutationObserver(update).observe(menu,{attributes:true,attributeFilter:['open']});
  reduced.addEventListener('change', update);
  navigator.connection?.addEventListener('change', update);
  if (videos.length > 1) track.after(controls);
  track.classList.add('camp-strip');
  count();
  update();
}
