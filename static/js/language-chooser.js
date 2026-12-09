'use strict';
(() => {
  const preferences = Array.isArray(navigator.languages) && navigator.languages.length
    ? navigator.languages
    : [navigator.language || ''];
  const selected = preferences
    .map(language => String(language).trim().toLowerCase().split(/[-_]/, 1)[0])
    .find(language => language === 'da' || language === 'en') || 'da';
  const { pathname, search, hash } = window.location;
  if (pathname === '/' || pathname === '/index.html') {
    window.location.replace(`/${selected}/${search}${hash}`);
  }
})();
