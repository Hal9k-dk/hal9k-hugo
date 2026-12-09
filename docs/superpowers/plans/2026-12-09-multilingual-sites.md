# Two-language Hugo sites Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Publish distinct Danish `/da/` and English `/en/` sites, choose the root destination from browser preferences, and render each shared post and sponsor source in both languages without duplicating media.

**Architecture:** Hugo’s language subdirectories and `sites.matrix.languages` produce the two HTML trees from translated static pages and shared post/sponsor sources. A small root-language chooser is a shared static HTML entry point; no runtime chrome overlay remains. One root sitemap is generated from both sites, while search and WordPress-ID JSON plus RSS are emitted only once under `/da/`.

**Tech Stack:** Hugo 0.168 extended, TOML configuration, Go templates, static HTML/JavaScript, Python standard-library site validator.

**Spec:** Approved in conversation on 2026-12-09; key decisions: Danish under `/da/`, English under `/en/`; break old unprefixed page URLs; use shared posts and sponsor sources rendered in both sites; no chrome overlay; root browser-language chooser; one combined root sitemap; static assets shared; compare main vs result size and ensure media is not duplicated.

## Global Constraints

- Hugo v0.168.0 extended is available at `/usr/local/bin/hugo`.
- Every published URL is language-prefixed (`/da/…` or `/en/…`); old unprefixed page URLs are not preserved as aliases.
- One source file per post and sponsor; Hugo renders those sources in both languages using a language matrix.
- Shared media, CSS, JS, fonts and other static files stay at the output root once; do not copy them into either language directory.
- `/da/index.json`, `/da/wordpress-ids.json`, and `/da/index.xml` are single Danish outputs; `/sitemap.xml` is one combined root sitemap.
- English and Danish static pages remain separate translated sources; language-specific interface text remains in the existing i18n files.
- The root chooser routes to the first supported language in `navigator.languages`, falls back to `navigator.language`, and defaults to Danish.
- Remove the chrome overlay and its data file; no article-body language transformation or session chrome flag.

## Review Focus

- URL path preservation, especially nested pages (`/hal9k/adress/`, `/hal9k/bestyrelsen/`, `/hal9k/vedtaegter/`) and sponsor details (`/sponsorat/<slug>/`): assert each is built below both language prefixes and not at the old unprefixed path.
- Matrix cascade coverage: assert one shared post and one shared sponsor source each produce exactly one HTML page under both `/da/` and `/en/`.
- Output-format duplication: assert exactly one `sitemap.xml`, `/da/index.json`, `/da/wordpress-ids.json`, and `/da/index.xml`; no per-language JSON/RSS/sitemap copies.
- Static asset duplication: compare shared-root media/CSS/JS hashes and assert no media/assets exist under `/da/` or `/en/`.
- Language chooser and local links: assert the root chooser handles `da`, `en`, unsupported-first-with-supported-fallback, and empty language lists; run `scripts/check_site.py` against the generated tree.
- Size comparison: build base `main` and the final branch with the same Hugo binary and the same LFS-populated `static/` tree; report total bytes and file counts by HTML, non-HTML, and static assets.

---

### Task 1: Prefix routes and share posts/sponsors

**Files:**
- Modify: `hugo.toml`
- Modify: `content/pages/*.html`, `content/pages/*.en.html`
- Modify: `content/posts/_index.md`, `content/posts/_index.en.md`, `content/posts/*.html`
- Modify: `content/sponsors/_index.md`, `content/sponsors/_index.en.md`, `content/sponsors/*.html`
- Test: temporary Hugo fixture under `/tmp/opencode` plus a clean full Hugo build

**Interfaces:**
- Produces: `sites.matrix.languages = ['da', 'en']` cascaded to every post and sponsor; per-section permalink rules use front-matter `slug` values, not explicit `url` destinations.
- Shared page URL rules: posts `/:slug/`; static pages `/:slug/` (where `slug` may contain nested path segments); sponsors `/sponsorat/:slug/`.

- [ ] **Step 1: Write the route assertions first** — assert fixture output for a page with `slug = "hal9k/bestyrelsen"` is `/da/hal9k/bestyrelsen/` and `/en/hal9k/bestyrelsen/`, and a post with matrix languages appears once at `/da/<slug>/` and once at `/en/<slug>/`.
- [ ] **Step 2: Run the fixture assertions against current config** — expected: fail because the current configuration has no language subdirectories and explicit `url` controls the output path.
- [ ] **Step 3: Configure routes** — set `defaultContentLanguageInSubdir = true`; set `disableDefaultSiteRedirect = true`; add section-keyed `permalinks.page` entries for `posts`, `pages`, and `sponsors`. Keep taxonomy paths under each language root.
- [ ] **Step 4: Convert explicit URLs to slugs** — for the 144 existing page/post/sponsor HTML sources, remove `url`; set `slug` to the current URL path without its leading/trailing slash and strip the `/en/` prefix from translated page siblings. Keep page sources in place; path-valued slugs preserve nested WordPress paths.
- [ ] **Step 5: Add shared-source cascades** — add `cascade.sites.matrix.languages = ['da', 'en']` to posts and sponsors section indexes. Keep translated section-index files, with language-specific titles/slugs, and ensure the cascades do not introduce duplicate sources.
- [ ] **Step 6: Build and verify routes** — run `hugo --destination /tmp/opencode/routes-out`; assert all static-page URLs have `/da/` and `/en/`, nested pages and sponsor routes match, shared post/sponsor sources have two language outputs, and old unprefixed content URLs are absent.

### Task 2: Remove chrome overlay and add root language chooser

**Files:**
- Modify: `layouts/_default/baseof.html`, `layouts/index.html`
- Create: `static/index.html`, `static/js/language-chooser.js`
- Delete: `static/js/chrome.js`, `data/chrome_en.toml`
- Modify: `static/js/site.js`

**Interfaces:**
- Root chooser: static `/index.html` links to `/da/` and `/en/`, loads the external chooser script, then replaces `/` with the first supported browser language.
- Shared assets continue to use root-relative `relURL`; language-specific page links use `relLangURL` or explicit `/da/` and `/en/` menu URLs.
- Search and legacy WordPress-ID redirects fetch the one Danish data output from `/da/index.json` and `/da/wordpress-ids.json`.

- [ ] **Step 1: Write chooser assertions first** — test `da-DK → /da/`, `en-US → /en/`, `[fr-FR, en-US] → /en/`, and unsupported/empty lists → `/da/`; assert a visible no-JS link remains available.
- [ ] **Step 2: Run chooser assertions against no chooser** — expected: fail because no root language selection exists.
- [ ] **Step 3: Add root static chooser** — external script only; use `location.replace`, never alter language-specific page content or chrome at runtime.
- [ ] **Step 4: Remove overlay wiring** — remove `site-chrome` metadata and `chrome.js` loading from the base template; delete the overlay script/map. Keep ordinary per-language i18n rendering and the normal language-switch link for translated pages.
- [ ] **Step 5: Point global data fetches at the Danish outputs** — change search index and WordPress-ID JSON fetches to `/da/...`.
- [ ] **Step 6: Build and verify** — root has chooser HTML, `/da/` and `/en/` homes render, no `chrome.js` or `site-chrome` references remain, and CSS/images/scripts still resolve from shared root paths.

### Task 3: HTML-only multilingual output and one combined sitemap

**Files:**
- Modify: `hugo.toml`
- Modify: `content/_index.md`, `content/_index.en.md`
- Create/modify: `layouts/index.combined.xml`
- Modify: `layouts/index.json`, `layouts/index.wordpressids.json`
- Modify: `layouts/partials/*` only where output links need `/da/` or `/en/`

**Interfaces:**
- Global output kinds produce HTML only.
- Danish home front matter explicitly requests HTML, RSS, JSON, WordPressIDs, and Combined; English home explicitly requests HTML only.
- Combined sitemap iterates `hugo.Sites` and emits each site’s canonical pages once at `/sitemap.xml`; the custom output format is root-only.

- [ ] **Step 1: Extend the fixture to assert output inventory** — expected files include one root `sitemap.xml`, one `/da/index.json`, one `/da/wordpress-ids.json`, one `/da/index.xml`, and no `/en/` JSON/RSS or `/da/`/`/en/` sitemap copies.
- [ ] **Step 2: Verify failure against current output configuration** — expected: duplicate per-language sitemap/JSON/RSS outputs or missing combined sitemap.
- [ ] **Step 3: Configure output kinds as HTML-only** — home’s per-source front matter opts the Danish home into the four necessary data/feed formats plus Combined; English home remains HTML-only. Sections, taxonomies, terms, and regular pages output HTML only.
- [ ] **Step 4: Generate the combined sitemap at root** — use a custom root output format from the Danish home; list canonical URLs from both language sites, including each home. Keep built-in sitemap generation disabled.
- [ ] **Step 5: Build and assert inventory** — verify all output paths above, the combined sitemap includes both `/da/` and `/en/` pages, and shared output assets appear only once.

### Task 4: Update validator and compare build sizes

**Files:**
- Modify: `scripts/check_site.py`
- Test: same Hugo build and Python standard-library validator

**Interfaces:**
- Validator reads `/da/index.json`, checks migrated published URLs beneath `/da/`, checks language-prefixed routes and links, and confirms no unprefixed content routes or duplicated LFS assets.

- [ ] **Step 1: Add failing assertions** — validate one translated page in each language, one matrix-rendered post/sponsor pair, root sitemap uniqueness, shared static assets, `/da/index.json`, and absence of an unprefixed old URL.
- [ ] **Step 2: Run validator against current assumptions** — expected: fail on missing root paths and `/index.json` location.
- [ ] **Step 3: Update `scripts/check_site.py`** — use language-prefixed routes and the sole Danish JSON; keep unpublished-content, broken-link, LFS-pointer, and duplicate-content checks.
- [ ] **Step 4: Build main baseline and final tree with identical assets** — export `main` to `/tmp/opencode/site-main`, copy the LFS-populated shared `static/` tree into it, and build both baseline and feature branch with `/usr/local/bin/hugo` v0.168.0.
- [ ] **Step 5: Compare and report** — report output total bytes and file counts grouped by HTML, other generated files, and static assets; confirm static files/hashes are present once at root and all extra content pages are HTML. Treat the single root chooser and combined sitemap as intentional infrastructure outputs, not duplicated media.
- [ ] **Step 6: Final verification** — run `hugo --minify` and `python3 scripts/check_site.py`; expected: clean build and validator PASS.
