(() => {
  const controls = document.querySelector('.route-controls');
  if (!controls) return;
  const captions = {
    ui: 'Design a landing page — AutoForge selects UIForge for page composition and interface craft.',
    motion: 'Animate an interface — AutoForge selects AnimForge for motion implementation and review.',
    quality: 'Review code — AutoForge selects QualityForge for focused engineering review.'
  };
  const buttons = Array.from(controls.querySelectorAll('button[data-route]'));
  controls.hidden = false;
  for (const button of buttons) button.addEventListener('click', () => {
    const route = button.dataset.route;
    if (!Object.hasOwn(captions, route)) return;
    controls.closest('.atlas').dataset.selected = route;
    for (const key of Object.keys(captions)) {
      document.getElementById('route-' + key).classList.toggle('active', key === route);
      document.getElementById('node-' + key).classList.toggle('active', key === route);
    }
    for (const item of buttons) item.setAttribute('aria-pressed', String(item === button));
    document.getElementById('route-caption').textContent = captions[route];
  });
})();
