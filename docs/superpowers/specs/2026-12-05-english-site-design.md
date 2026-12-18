# English version of hal9k.dk — design

**Intent:** Serve an English version of hal9k.dk automatically to non-Danish browsers, without touching any existing Danish URL.

**Decisions made with the owner:**
- Canonical Hugo multilingual: Danish stays at the site root (default language), English builds under `/en/`. Existing URLs, SEO and the WordPress-ID redirect chain are untouched.
- Auto-serve: small inline script on the Danish front page redirects non-Danish browsers to `/en/` once per browser session (back button works, no trap). Server-side Accept-Language redirect was rejected: the web server config is outside this repo.
- Translated content: all static pages and sponsors, written by the agent from the Danish originals — **except** the bylaws (`vedtægter`), which stay Danish-only and are linked as-is from the English site.
- Articles: the 118 posts stay Danish-only. The English front page still shows the article cards (Danish titles/text) but not the search box.
- UI strings move to `i18n/da.toml` + `i18n/en.toml`; per-language menus in `hugo.toml`; header gets a DA/EN switch; `<head>` gets `hreflang` alternates.

**Non-goals:** translating posts, translating categories/tags/author terms, server-side redirects, auto-translation tooling.
