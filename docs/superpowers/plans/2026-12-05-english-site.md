# English Site Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** English version of hal9k.dk under `/en/`, auto-served to non-Danish browsers via a session-scoped redirect, with translated static pages and Danish-only articles.

**Architecture:** Hugo multilingual (`da` at root = default, `en` under `/en/`). UI strings in `i18n/{da,en}.toml`. English content as `.en.html` siblings. Danish front page carries a tiny inline redirect script; both `<head>`s get hreflang alternates.

**Tech Stack:** Hugo (static site), TOML i18n, vanilla JS.

**Spec:** `docs/superpowers/specs/2026-12-05-english-site-design.md`

## Global Constraints

- No existing Danish URL may change. Danish = `defaultContentLanguage`, weight 1; `defaultContentLanguageInSubdir = false`.
- Bylaws (`content/pages/vedtaegter.html`) get no English version; English references link the Danish page.
- Articles (posts) stay Danish-only: no `.en` post files, English front page renders Danish post cards directly.
- Deploy is push-to-main → server `git pull`; nothing to change there.
- Hugo is not installed locally — verify with `hugo --renderToMemory` if available, else install/verify via the CI path (binary download) before finishing.

## Review Focus

- Old links must keep working: any `/da/` prefix appearing in generated Danish URLs is a bug (test: Danish page permalinks equal current paths).
- The redirect must not trap Danish browsers or fight the back button (session-only, only on `/` root path, only when `navigator.language` is not `da*`).
- The WordPress-ID redirect JSON (`index.wordpressids.json`) must stay Danish-only output (test: its content unchanged).
- English pages must set `lang="en"` in `<html>` and correct `og:locale` (test: rendered HTML head).
- Every English nav/footer link must resolve (no 404s from untranslated targets) (test: crawl `/en/` pages for hrefs → all resolve).

---

### Task 1: Multilingual scaffolding + i18n strings

**Files:**
- Modify: `hugo.toml`
- Create: `i18n/da.toml`, `i18n/en.toml`
- Modify: `layouts/_default/baseof.html`, `layouts/index.html`, `layouts/404.html`, `layouts/_default/single.html`, `layouts/_default/list.html`, `layouts/partials/card.html`, `layouts/partials/pagination.html`, `layouts/partials/search.html`
- Modify: `static/js/site.js`, `static/js/theme.js`

**Interfaces:**
- Produces: i18n keys used by all later tasks. Naming: `skipToContent`, `mainMenu`, `darkTheme`, `lightTheme`, `themeToggle`, `footerOpeningHours`, `footerAssociation`, `footerExplore`, `allArticles`, `allPages`, `faq`, `contact`, `privacy`, `rss`, `readMore`, `commentsFromOldSite`, `moreArticles`, `newer`, `older`, `pageXofY`, `searchArticles`, `searchPlaceholder`, `searchError`, `oneResult`, `nResults`, `showingFirst`, `notFoundTitle`, `notFoundBody`, `notFoundArchiveLink`, `notFoundAllPages`, `notFoundHome`, `archiveEyebrow`, `heroEyebrow`, `heroTitle1`, `heroTitle2`, `heroTitle3`, `heroIntro`, `heroCta`, `heroWhat`, `heroPanelIdeas`, `studioEyebrow`, `projectsHeading`, `articleEyebrow`, `langSwitch`.

- [ ] **Step 1: Add `[languages]` block to `hugo.toml`** — `da` (weight 1, all current root params/menus move under it), `en` (`languageCode en-US`, weight 2, `params.description` in English, English `[[menus.main]]` entries: Visit us `/en/find-os/`, About Hal9k `/en/hal9k/`, Wiki ↗ external, T-shirts `/en/t-shirts/`, Become a member `/en/bliv-medlem/`). Keep `[permalinks]`, outputs, taxonomies global (same for both languages).

- [ ] **Step 2: Create `i18n/da.toml` and `i18n/en.toml`** with every key above. Danish values = the exact strings currently hardcoded in the templates; English values = translations (e.g. `readMore = 'Read more →'`, `heroEyebrow = 'A PLACE FOR CURIOUS PEOPLE'`, `notFoundTitle = 'There is nothing here.'`).

- [ ] **Step 3: Replace hardcoded strings in templates** with `{{ i18n "key" }}`. `baseof.html`: `lang="{{ site.Language.Lang }}"`, skip-link, nav aria-label, theme-toggle label, footer (3 column headings + address block stays literal + opening-hours link, association links, explore links, RSS). `index.html`: hero eyebrow/h1 lines/intro/CTAs, terminal panel line `GODE IDÉER` → key `heroPanelIdeas` (panel otherwise literal), section eyebrow + heading + "Alle artikler →". `404.html`: eyebrow `404 · {{ i18n "notFoundTitle" }}` stays, heading/body/links. `single.html`: back-link labels, "Flere artikler" aria, comments heading. `list.html`: eyebrow `HAL9K · ARKIV`. `card.html`: "Læs mere →". `pagination.html`: `← Nyere`, `Ældre →`, `Side X af Y` via `{{ i18n "pageXofY" (dict "Page" $p.PageNumber "Total" $p.TotalPages) }}`. `search.html`: label + placeholder.

- [ ] **Step 4: Make JS strings language-aware** — in `baseof.html` add `<meta name="site-i18n" content='{{ (dict "searchError" (i18n "searchError") "oneResult" (i18n "oneResult") "nResults" (i18n "nResults") "showingFirst" (i18n "showingFirst") "dark" (i18n "darkTheme") "light" (i18n "lightTheme")) | jsonify }}'>` (escape quotes); `site.js` reads it for the four search strings; `theme.js` reads it for the two button titles. Fallback to current Danish strings when the meta tag is absent.

- [ ] **Step 5: Build check** — `hugo --renderToMemory --quiet` (or local binary) succeeds with no template errors; spot-check `public/index.html` still contains the Danish hero and `public/en/index.html` the English one (when rendering to disk).

- [ ] **Step 6: Commit** — `feat: multilingual scaffolding (da/en) with i18n strings`

### Task 2: English static content

**Files:**
- Create: `content/pages/_index.en.md`, `content/pages/adress.en.html`, `content/pages/bestyrelsen.en.html`, `content/pages/bliv-medlem.en.html`, `content/pages/databeskyttelse.en.html`, `content/pages/find-os.en.html`, `content/pages/hal9k.en.html`, `content/pages/historie.en.html`, `content/pages/kontakt.en.html`, `content/pages/regnskab.en.html`, `content/pages/sporgsmal-vi-bliver-stillet-hele-tiden.en.html`, `content/pages/t-shirts.en.html` (no vedtaegter.en)
- Create: `content/sponsors/_index.en.md`, `content/sponsors/*.en.html` for each existing sponsor page
- Create: `content/authors/_index.en.md`, `content/tags/_index.en.md`, `content/categories/_index.en.md` (only if needed for `/en/` lists to resolve)

**Interfaces:**
- Consumes: i18n keys from Task 1.
- Produces: `/en/...` URLs mirroring the Danish ones (same slugs, `.en.html` front matter keeps `url:` stripped of language prefix — verify Hugo maps them under `/en/`).

- [ ] **Step 1: Write the English translations** — copy each Danish file, rename with `.en.html` suffix, translate the body HTML and `title` in the front matter. Keep front matter fields (`date`, `wordpress_id`, `authors`, etc.) as in the original except: drop `url:` if Hugo then generates the same path; if a `url:` is present keep it (Hugo prefixes `/en` automatically for the non-default language). Do NOT create `vedtaegter.en.html`.
- [ ] **Step 2: Sponsors** — translate `_index.md` and each sponsor page.
- [ ] **Step 3: Build check** — all `/en/` pages exist in output; `/en/hal9k/vedtaegter/` does NOT exist; `/en/t-shirts/` renders English.
- [ ] **Step 4: Commit** — `feat: English translations of static pages and sponsors`

### Task 3: Front page redirect + language switch + hreflang

**Files:**
- Modify: `layouts/index.html` (inline redirect script on Danish home only)
- Modify: `layouts/_default/baseof.html` (hreflang alternates, DA/EN header switch)

**Interfaces:**
- Consumes: i18n `langSwitch` key ("English"/"Dansk").

- [ ] **Step 1: Redirect script** — inline in `layouts/index.html`, only rendered for `site.Language.Lang == "da"` home page. Logic: `if (!/^da\b/.test(navigator.language) && !sessionStorage.getItem('en-redirect')) { sessionStorage.setItem('en-redirect','1'); location.replace('/en/'); }`
- [ ] **Step 2: hreflang alternates in baseof `<head>`** — for translated pages use `.Translations`/`.AllTranslations` to emit `<link rel="alternate" hreflang="da" href>` + `en` + `x-default` (root language URL).
- [ ] **Step 3: Header language switch** — in baseof nav: link to the other language's version of the current page (`range .AllTranslations`), fallback to that language's home when no translation exists. Label: "English" on Danish pages, "Dansk" on English pages.
- [ ] **Step 4: Build + verify** — Danish home contains the redirect script; `/en/` head contains `hreflang="en"` and `hreflang="x-default"`; header shows switch on both.
- [ ] **Step 5: Commit** — `feat: auto-redirect to /en/ for non-Danish browsers, hreflang, DA/EN switch`

### Task 4: English front page + verification

**Files:**
- Modify: `layouts/index.html` (language-conditional hero vs. English hero; article section pulls Danish posts directly via `where site.Sites "Language.Lang" "da"` — articles section hidden from search on EN)

**Interfaces:**
- Consumes: i18n keys, English content from Task 2.

- [ ] **Step 1: Language-aware front page** — the hero and section headings already use i18n (Task 1); ensure the article cards on `/en/` list the Danish posts (they will, since posts have no `en` translation — Hugo's default: untranslated content is skipped. If the cards come out empty, pull the Danish posts explicitly: `site.Sites` → the `da` site's regular pages). Search partial only on Danish home.
- [ ] **Step 2: Full verification** — build to disk; check: every Danish URL from `git ls-files content` renders at the same path; `/en/` equivalents exist for all pages except vedtægter; `/en/` front page shows article cards; header/footer/404 strings in English; `wordpress-ids.json` byte-identical to before (build main branch, diff).
- [ ] **Step 3: Commit** — `feat: English front page with Danish article cards`

---

## Post-plan note

Verification (Task 4) compares pre/post builds of Danish output to prove no Danish URL changed; that is the whole risk surface for existing visitors and the WordPress redirect chain.
