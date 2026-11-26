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
  if (q) {
    q.addEventListener('input', run);
    // Search button / Enter: open the story if there is exactly one match, otherwise list the matches
    $('searchForm').addEventListener('submit', e => {
      e.preventDefault(); run();
      const links = out.querySelectorAll('a');
      if (links.length === 1) location.href = links[0].href;
    });
  }

  // Forms post to the endpoint in <body data-form> (FormSubmit.co), so submissions arrive by email.
  const endpoint = document.body.dataset.form || '';
  const send = async (form, status, subject, okText) => {
    const btn = form.querySelector('button[type=submit], button:not([type])');
    const data = Object.fromEntries(new FormData(form));
    if (data._honey) return;                     // bot trap
    delete data._honey;
    if (endpoint.includes('CHANGE-ME')) {
      status.textContent = 'This form is not connected yet. Please try again soon.';
      return;
    }
    btn.disabled = true; status.textContent = 'Sending…';
    try {
      const r = await fetch(endpoint, {
        method: 'POST',
        headers: {'Content-Type': 'application/json', Accept: 'application/json'},
        body: JSON.stringify({...data, _subject: subject, _template: 'table', _captcha: 'false'})
      });
      const j = await r.json().catch(() => ({}));
      if (!r.ok || String(j.success) === 'false') throw new Error(j.message || r.status);
      status.textContent = okText;
      form.reset();
    } catch {
      status.textContent = 'Sorry, that did not go through. Please try again in a moment.';
    } finally { btn.disabled = false; }
  };

  const nl = $('nlForm');
  if (nl) nl.addEventListener('submit', e => {
    e.preventDefault();
    send(nl, $('nlOk'), 'New SweetestNews newsletter subscriber', 'Thanks! You are on the list.');
  });

  const cf = $('contactForm');
  if (cf) {
    const pick = () => { if (location.hash === '#advertise') $('topic').value = 'Advertising'; };
    pick(); addEventListener('hashchange', pick);
    cf.addEventListener('submit', e => {
      e.preventDefault();
      send(cf, $('contactOk'), 'SweetestNews contact: ' + $('topic').value, 'Thanks! Your message was sent. We will reply by email.');
    });
  }

  // "Subscribe" buttons jump to the newsletter box and put the cursor in the email field
  document.querySelectorAll('[data-focus]').forEach(a => a.addEventListener('click', () => {
    setTimeout(() => { const f = $(a.dataset.focus); if (f) f.focus({preventScroll: true}); }, 400);
  }));

  const copy = $('copyLink');
  if (copy) copy.addEventListener('click', async () => {
    try { await navigator.clipboard.writeText(location.href); copy.textContent = 'Link copied'; }
    catch { copy.textContent = 'Copy failed'; }
    setTimeout(() => { copy.textContent = 'Copy link'; }, 2000);
  });
})();
