(() => {
  const section = document.querySelector('#instagram');
  const dialog = section?.querySelector('dialog');
  if (!dialog?.showModal) return;
  for (const card of section.querySelectorAll('.instagram-grid a')) {
    card.setAttribute('aria-haspopup', 'dialog');
    card.addEventListener('click', event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      const image = card.querySelector('img');
      dialog.querySelector('img').src = image.src;
      dialog.querySelector('img').alt = image.alt;
      dialog.querySelector('p').textContent = card.dataset.caption;
      dialog.querySelector('a').href = card.href;
      dialog.showModal();
      dialog.scrollTop = 0;
    });
  }
  dialog.addEventListener('click', event => {
    if (event.target === dialog) dialog.close();
  });
})();
