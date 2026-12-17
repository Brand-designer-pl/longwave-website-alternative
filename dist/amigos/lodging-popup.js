'use strict';

const links = document.querySelectorAll('a[data-lodging-popup]');
if (links.length && typeof HTMLDialogElement !== 'undefined') {
  const popup = document.createElement('dialog');
  popup.className = 'lw-draft-popup';
  popup.setAttribute('aria-label', 'Rezerwacja noclegu Longwave');
  popup.innerHTML = '<button type="button" class="lw-draft-close" aria-label="Zamknij"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m6 6 12 12M18 6 6 18"/></svg></button><iframe title="Formularz rezerwacji noclegu"></iframe>';
  document.body.append(popup);
  const frame = popup.querySelector('iframe');
  let trigger;
  for (const link of links) link.addEventListener('click', event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey || !popup.showModal) return;
    event.preventDefault();
    trigger = link;
    frame.src = link.href;
    popup.showModal();
  });
  popup.querySelector('button').onclick = () => popup.close();
  popup.addEventListener('close', () => {
    frame.removeAttribute('src');
    trigger?.focus();
  });
  window.addEventListener('message', event => {
    if (event.origin === 'https://app.longwaveboards.com' && event.source === frame.contentWindow &&
        event.data === 'lw-close-booking') popup.close();
  });
}
