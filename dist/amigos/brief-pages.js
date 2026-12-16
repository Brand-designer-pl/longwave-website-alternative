(() => {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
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

  if (reels.length > 1 && reels[0].hasAttribute('data-camp-loop') && 'ResizeObserver' in window) {
    initCampStrip(reels[0].parentElement, reels);
    return;
  }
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
      // If autoplay is blocked, the poster remains visible.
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

// Łazy uses the home filmstrip pace and pauses scrolling during navigation.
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
  const step = () => videos[1].offsetLeft - videos[0].offsetLeft;
  const end = () => track.scrollWidth - track.clientWidth;
  function count() {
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
      else if (v.paused) v.play().catch(() => {});
    });
    run();
  }
  new IntersectionObserver(entries => {
    visible = entries[entries.length - 1].isIntersecting;
    update();
  }).observe(track);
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
  new ResizeObserver(() => { count(); run(); }).observe(track);
  document.addEventListener('visibilitychange', update);
  if (menu) new MutationObserver(update).observe(menu,{attributes:true,attributeFilter:['open']});
  reduced.addEventListener('change', update);
  navigator.connection?.addEventListener('change', update);
  track.after(controls);
  track.classList.add('camp-strip');
  count();
  update();
}
