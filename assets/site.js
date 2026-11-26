// SweetestNews — menu, search, newsletter, share
(() => {
  const $ = id => document.getElementById(id);

  const today = $('today');
  if (today) today.textContent = new Date().toLocaleDateString('en-US', {weekday: 'long', year: 'numeric', month: 'long', day: 'numeric'});
  const yr = $('yr');
  if (yr) yr.textContent = new Date().getFullYear();

  const toggle = (btn, el, after) => btn && el && btn.addEventListener('click', () => {
    const open = el.classList.toggle('open');
    btn.setAttribute('aria-expanded', open);
    if (open && after) after();
  });
  toggle($('burger'), $('menu'));
  toggle($('searchBtn'), $('search'), () => $('q').focus());

  // search across the article index embedded on every page
  const idx = window.SN_INDEX || [];
  const base = document.body.dataset.base || '';
  const q = $('q'), out = $('results');
  const esc = s => String(s).replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
  const run = () => {
    const term = q.value.trim().toLowerCase();
    if (!term) { out.innerHTML = ''; return; }
    const hits = idx.filter(a => (a.title + ' ' + a.dek + ' ' + a.category).toLowerCase().includes(term));
    out.innerHTML = hits.length
      ? hits.map(a => `<li><a href="${base}articles/${esc(a.slug)}.html">${esc(a.title)}</a></li>`).join('')
      : '<li style="padding:8px 0;color:var(--mute)">No stories match that search.</li>';
  };
  if (q) { q.addEventListener('input', run); $('searchForm').addEventListener('submit', e => { e.preventDefault(); run(); }); }

  const nl = $('nlForm');
  if (nl) nl.addEventListener('submit', e => {
    e.preventDefault();
    $('nlOk').textContent = 'Thanks! Check your inbox to confirm your subscription.';
    nl.reset();
  });

  const copy = $('copyLink');
  if (copy) copy.addEventListener('click', async () => {
    try { await navigator.clipboard.writeText(location.href); copy.textContent = 'Link copied'; }
    catch { copy.textContent = 'Copy failed'; }
    setTimeout(() => { copy.textContent = 'Copy link'; }, 2000);
  });
})();
