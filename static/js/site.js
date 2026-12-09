'use strict';
// UI strings come from the site-i18n meta tag (set per language in baseof.html).
// Danish is the fallback so cached pages without the meta keep working.
const I18N = (() => { try { const m = document.querySelector('meta[name="site-i18n"]'); return m ? JSON.parse(m.content) : {}; } catch (_) { return {}; } })();
const msg = (da, key) => I18N[key] || da;
const siteLanguage = document.documentElement.lang === 'en' ? 'en' : 'da';
let indexPromise;
// A failed load is forgotten so the next search can retry it. The lowercased
// search text (title, author names and slugs, body) is built once here rather
// than on every keystroke.
const loadIndex = () => indexPromise ||= fetch('/da/index.json').then(r => { if (!r.ok) throw new Error('Index unavailable'); return r.json(); }).then(index => { index.articles.forEach(a => { a.haystack = (a.title + ' ' + (a.authors || []).join(' ') + ' ' + a.text).toLocaleLowerCase('da'); }); return index; }).catch(error => { indexPromise = undefined; throw error; });
const query = new URLSearchParams(location.search);
const legacyId = query.get('p') || query.get('page_id') || query.get('attachment_id');
if (legacyId && /^\d+$/.test(legacyId)) {
  fetch('/da/wordpress-ids.json').then(r => r.json()).then(ids => { const target = ids[legacyId]; if (target && target.startsWith('/')) location.replace(target + location.hash); }).catch(() => {});
}
// Reimplementation of the battery-life calculator from the original article.
const calculator = document.querySelector('.calculator');
if (calculator) {
  const field = id => document.getElementById(id);
  const duration = hours => {
    if (!Number.isFinite(hours) || hours < 0) return '—';
    const mins = Math.floor(hours * 60);
    return `${Math.floor(mins / 1440)} days ${Math.floor(mins / 60) % 24} hours ${mins % 60} mins`;
  };
  const recalc = () => {
    field('deeplifetime').textContent = duration(Number(field('capacity').value) / Number(field('deepconsumption').value));
    field('lightlifetime').textContent = duration(Number(field('capacity').value) / Number(field('lightconsumption').value));
  };
  calculator.addEventListener('input', event => {
    if (event.target.id === 'numbatts') {
      field('capacity').value = Number(event.target.value) * 2000;
      const image = field('batteryimgs').querySelector('img');
      if (image) field('batteryimgs').replaceChildren(...Array.from({length: Number(event.target.value)}, () => image.cloneNode()));
    }
    if (event.target.id === 'deepinterval') field('deepconsumption').value = 1 + 100 * 10 / (Number(event.target.value) * 60);
    recalc();
  });
  field('deepconsumption').value = 1 + 100 * 10 / (Number(field('deepinterval').value) * 60);
  recalc();
}
const search = document.getElementById('search');
if (search) {
  let timer;
  search.addEventListener('input', () => {
    clearTimeout(timer);
    timer = setTimeout(async () => {
      const value = search.value.trim().toLocaleLowerCase('da');
      const results = document.getElementById('search-results');
      const status = document.getElementById('search-status');
      results.replaceChildren(); status.textContent = '';
      if (value.length < 2) return;
      try {
        const index = await loadIndex();
        if (value !== search.value.trim().toLocaleLowerCase('da')) return;
        const words = value.split(/\s+/);
        const matches = index.articles.filter(a => words.every(w => a.haystack.includes(w)));
        // Cap the list so a short query doesn't push the article cards far down the page.
        const shown = matches.slice(0, 20);
        // The prefix comes from the i18n meta without the count — append it here.
        status.textContent = (matches.length === 1 ? msg('1 artikel fundet', 'searchOneResult') : matches.length + ' ' + msg('artikler fundet', 'searchNPlural')) + (matches.length > shown.length ? ' – ' + msg('viser de første', 'searchShowingFirstPrefix') + ' ' + shown.length : '');
        shown.forEach(a => { const li = document.createElement('li'); const link = document.createElement('a'); link.href = a.url.replace(/^\/(?:da|en)\//, `/${siteLanguage}/`); link.textContent = a.title; li.append(link); results.append(li); });
      } catch (_) { status.textContent = msg('Søgning kunne ikke indlæses. Prøv igen.', 'searchError'); }
    }, 180);
  });
}
