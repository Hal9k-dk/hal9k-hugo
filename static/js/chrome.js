'use strict';
// English chrome overlay for Danish pages. Readers who arrived from the English
// site (session flag 'hal9k-lang' = 'en') — or non-Danish browsers deep-linked
// into a Danish page — get the nav, footer, labels and links in English while
// the article itself stays the Danish original. The front page is excluded;
// it has its own auto-redirect.
(() => {
  const read = k => { try { return sessionStorage.getItem(k); } catch (_) { return null; } };
  const write = (k, v) => { try { sessionStorage.setItem(k, v); } catch (_) {} };
  // Record an explicit language choice from the header switch (both directions).
  document.addEventListener('click', e => {
    const sw = e.target.closest ? e.target.closest('.lang-switch') : null;
    if (sw) write('hal9k-lang', sw.getAttribute('hreflang') === 'en' ? 'en' : 'da');
  });
  if (document.documentElement.lang !== 'da') return;
  if (location.pathname === '/') return;
  const flag = read('hal9k-lang');
  const browserNonDa = !/^da\b/.test(navigator.language || '');
  if (!(flag === 'en' || (flag === null && browserNonDa))) return;
  let M = null;
  try { const m = document.querySelector('meta[name="site-chrome"]'); M = m ? JSON.parse(m.content) : null; } catch (_) {}
  if (!M) return;
  // Hand the English strings to site.js/theme.js before they parse site-i18n.
  try {
    const s = document.querySelector('meta[name="site-i18n"]');
    if (s) s.content = JSON.stringify(Object.assign({}, JSON.parse(s.content), M.js));
  } catch (_) {}
  const swap = () => {
    const map = M.text || {};
    const walkText = root => {
      const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
      const nodes = []; let n;
      while ((n = walker.nextNode())) nodes.push(n);
      for (const t of nodes) {
        const key = t.nodeValue.trim();
        if (key && map[key]) t.nodeValue = t.nodeValue.replace(key, map[key]);
      }
    };
    const walkAria = root => {
      for (const el of root.querySelectorAll('[aria-label]')) {
        const v = map[el.getAttribute('aria-label')];
        if (v) el.setAttribute('aria-label', v);
      }
    };
    // Chrome regions only — never the article body.
    for (const el of document.querySelectorAll('header, footer, a.skip, a.back, .search, .read-more, .comments h2, .list-page > .eyebrow, .list-page > h1, .pagination, section.single')) {
      walkText(el); walkAria(el);
    }
    // Pagination counters carry numbers: "Side 2 af 10" -> "Page 2 of 10".
    for (const el of document.querySelectorAll('.pagination span')) {
      el.textContent = el.textContent.replace(/Side (\d+) af (\d+)/, (_, a, b) => (M.js.pageOf || 'Page {0} of {1}').replace('{0}', a).replace('{1}', b));
    }
    // Dates: "27. august 2015" -> "27 August 2015" (built local to avoid tz shifts).
    for (const el of document.querySelectorAll('.card-meta time[datetime], .byline time[datetime]')) {
      const parts = (el.getAttribute('datetime') || '').split('-').map(Number);
      if (parts.length === 3 && parts[0] > 0) el.textContent = new Date(parts[0], parts[1] - 1, parts[2]).toLocaleDateString('en', { day: 'numeric', month: 'long', year: 'numeric' });
    }
    const search = document.getElementById('search');
    if (search && M.js.searchPlaceholder) search.setAttribute('placeholder', M.js.searchPlaceholder);
    // Repoint chrome links to the English pages where they exist. Bylaws and
    // privacy stay Danish (no English translation), so they are absent here.
    for (const a of document.querySelectorAll('header a[href], footer a[href], a.back[href], section.single a[href]')) {
      const to = (M.href || {})[a.getAttribute('href')];
      if (to) a.setAttribute('href', to);
    }
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', swap);
  else swap();
})();
