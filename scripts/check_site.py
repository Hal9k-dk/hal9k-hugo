#!/usr/bin/env python3
"""Validate both language trees and shared assets using Python's stdlib."""
from html.parser import HTMLParser
import hashlib
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urljoin, urlsplit
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = (Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / 'public').resolve()
errors = set()


class Links(HTMLParser):
    def __init__(self, path):
        super().__init__(convert_charrefs=True)
        self.path = path

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        for key in ('href', 'src', 'poster'):
            value = attrs.get(key, '')
            if not value or value.startswith(('#', 'mailto:', 'tel:', 'data:', '//')):
                continue
            u = urlsplit(value)
            if u.scheme or u.netloc:
                continue
            base = '/' + str(self.path.parent.relative_to(PUBLIC)) + '/'
            dest = PUBLIC / unquote(urlsplit(urljoin(base, value)).path).lstrip('/')
            if dest.is_dir():
                dest = dest / 'index.html'
            if not dest.exists():
                errors.add(f'{self.path.relative_to(PUBLIC)}: missing {value}')
        if tag == 'script' and not attrs.get('src'):
            errors.add(f'{self.path.relative_to(PUBLIC)}: unexpected inline script')


class CardLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.active = False
        self.hrefs = []
        self.finished = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'article' and 'card' in attrs.get('class', '').split() and not self.finished:
            self.active = True
        elif tag == 'a' and self.active and attrs.get('href'):
            self.hrefs.append(attrs['href'])

    def handle_endtag(self, tag):
        if tag == 'article' and self.active:
            self.active = False
            self.finished = True


def require_file(relative):
    if not (PUBLIC / relative).is_file():
        errors.add(f'Missing expected output: /{relative}')


if not (PUBLIC / 'index.html').is_file():
    sys.exit(f'Build first: hugo --minify --destination {PUBLIC}')

# Language-specific pages and outputs.
for route in (
    'index.html', 'en/index.html',
    'find-os/index.html', 'en/find-os/index.html',
    't-shirts/index.html', 'en/t-shirts/index.html',
    'kitchenscale/index.html', 'en/kitchenscale/index.html',
    'sponsorat/kabi/index.html', 'en/sponsorat/kabi/index.html',
    'index.json', 'wordpress-ids.json', 'index.xml',
    'sitemap.xml',
):
    require_file(route)

for route in (
    'da/index.html', 'da/find-os/index.html', 'da/kitchenscale/index.html',
    'en/index.json', 'en/wordpress-ids.json', 'en/index.xml',
    'da/sitemap.xml', 'en/sitemap.xml',
):
    if (PUBLIC / route).exists():
        errors.add(f'Unexpected duplicate output: /{route}')
if (PUBLIC / 'da').exists():
    errors.add('Danish pages must not be published under /da/')

sitemaps = list(PUBLIC.rglob('sitemap.xml'))
if sitemaps != [PUBLIC / 'sitemap.xml']:
    errors.add(f'Expected one combined root sitemap, found {len(sitemaps)}')
else:
    try:
        tree = ET.parse(PUBLIC / 'sitemap.xml')
        ns = {'sm': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
        urls = [node.text for node in tree.findall('.//sm:loc', ns)]
        if not urls:
            errors.add('Combined sitemap has no URLs')
        if len(urls) != len(set(urls)):
            errors.add('Combined sitemap contains duplicate URLs')
        for url in urls:
            path = urlsplit(url).path
            if path.startswith('/da/'):
                errors.add(f'Sitemap URL must not use the /da/ prefix: {url}')
            if not path.startswith('/en/') and path != '/' and not (PUBLIC / unquote(path).lstrip('/') / 'index.html').is_file():
                errors.add(f'Sitemap URL has no matching page: {url}')
    except (ET.ParseError, OSError) as exc:
        errors.add(f'Cannot parse combined sitemap: {exc}')

# All source static files are shared at the output root, once and unchanged.
def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(chunk)
    return h.digest()


for source in (ROOT / 'static').rglob('*'):
    if not source.is_file():
        continue
    relative = source.relative_to(ROOT / 'static')
    deployed = PUBLIC / relative
    if not deployed.is_file():
        errors.add(f'Missing shared static file: {relative}')
    elif digest(source) != digest(deployed):
        errors.add(f'Shared static file changed: {relative}')
    # The static root chooser was removed; no static file may overwrite a page.
    for lang in ('en',):
        if (PUBLIC / lang / relative).exists():
            errors.add(f'Shared static file duplicated under /{lang}/: {relative}')

# English is the only language subtree, and it contains HTML only.
for path in (PUBLIC / 'en').rglob('*'):
    if path.is_file() and path.suffix.lower() != '.html':
        errors.add(f'Unexpected non-HTML English output: {path.relative_to(PUBLIC)}')

html_files = list(PUBLIC.rglob('*.html'))
for path in html_files:
    Links(path).feed(path.read_text())

report = json.loads((ROOT / 'migration/report.json').read_text())
duplicate_ids = set()
for source in (ROOT / 'migration/duplicates').glob('*.html'):
    front, _ = json.JSONDecoder().raw_decode(source.read_text())
    if front.get('wordpress_id'):
        duplicate_ids.add(front['wordpress_id'])

def is_redirect(path, target):
    if not path.is_file():
        return False
    text = path.read_text()
    return ('http-equiv="refresh"' in text or 'http-equiv=refresh' in text) and target in text


published_urls = set()
for page in report['pages']:
    url = unquote(page['url']).strip('/')
    if page['published']:
        if page.get('id') in duplicate_ids:
            built = [
                PUBLIC / url / 'index.html',
                PUBLIC / 'en' / url / 'index.html',
            ]
            if any(p.is_file() and not is_redirect(p, '/floppy-disks-the-best-tv-remote-for-kids/') for p in built):
                errors.add(f'Duplicate WordPress page was built: /{url}/')
            continue
        published_urls.add('/' + url + '/')
        if not (PUBLIC / url / 'index.html').is_file():
            errors.add(f'Migrated Danish page not built: /{url}/')

# Imported non-public records must never enter the deployable content tree.
for source in (ROOT / 'content').rglob('*.html'):
    front, _ = json.JSONDecoder().raw_decode(source.read_text())
    if front.get('wordpress_id') and front.get('wordpress_status') != 'publish':
        errors.add(f'Non-published WordPress record in content: {source.relative_to(ROOT)}')

# Every URL the site served before the multilingual change must still resolve,
# either as a page or as an alias redirect. Term URLs now come from titles, so
# this is the check that catches a title edit silently dropping a URL.
for line in (ROOT / 'migration/old-urls.txt').read_text().splitlines():
    if not line.strip() or line.startswith('#'):
        continue
    path = unquote(line.strip()).strip('/')
    if not ((PUBLIC / path / 'index.html').is_file() or (PUBLIC / path).is_file()):
        errors.add(f'Old URL no longer resolves: /{path}/')

# The sponsor index is a new published section; do not mistake it for an old WP record.
published_urls.add('/sponsorer/')
for page in report['pages']:
    url = unquote(page['url']).strip('/')
    if not page['published'] and '/' + url + '/' not in published_urls:
        if (PUBLIC / url / 'index.html').exists():
            errors.add(f'Unpublished WordPress record was built: /{url}/')

index_path = PUBLIC / 'index.json'
index = {}
if index_path.is_file():
    index = json.loads(index_path.read_text())
    urls = [article['url'] for article in index['articles']]
    if any(url.startswith('/en/') or url.startswith('/da/') for url in urls):
        errors.add('Danish JSON contains a prefixed article URL')
    if any(not (PUBLIC / unquote(url).lstrip('/') / 'index.html').is_file() for url in urls):
        errors.add('Danish JSON contains an article URL that was not built')
    if any(article.get('urlEn') and not article['urlEn'].startswith('/en/') for article in index['articles']):
        errors.add('Danish JSON contains a malformed English article URL')
    duplicate_url = '/floppy-disks-the-best-tv-remote-for-kids-2/'
    if any(article['url'] == duplicate_url for article in index['articles']):
        errors.add('Duplicate Floppy Disks article is still indexed')
    if any(
        not is_redirect(p, '/floppy-disks-the-best-tv-remote-for-kids/')
        for p in (PUBLIC / duplicate_url.lstrip('/') / 'index.html', PUBLIC / 'en' / duplicate_url.lstrip('/') / 'index.html')
        if p.is_file()
    ):
        errors.add('Duplicate Floppy Disks URL must only be a redirect to the canonical article')
else:
    errors.add('Missing /index.json')

# A few representative cards must stay inside their own language tree.
for lang, section in (('da', ''), ('en', 'en/')):
    path = PUBLIC / section / 'artikler' / 'index.html'
    if not path.is_file():
        errors.add(f'Missing listing page: /{section}artikler/')
        continue
    cards = CardLinks()
    cards.feed(path.read_text())
    if not cards.finished:
        errors.add(f'No card found on /{section}artikler/')
        continue
    for href in cards.hrefs:
        if not href.startswith('/'):
            continue
        if lang == 'en' and not href.startswith('/en/'):
            errors.add(f'English card links outside /en/: {href}')
        if lang == 'da' and href.startswith(('/en/', '/da/')):
            errors.add(f'Danish card links to a prefixed URL: {href}')

for file in PUBLIC.rglob('*'):
    if not file.is_file():
        continue
    if file.suffix.lower() in {'.php', '.sql', '.tar', '.log'}:
        errors.add(f'Unexpected deployment file: {file.relative_to(PUBLIC)}')
    with file.open('rb') as stream:
        if stream.read(80).startswith(b'version https://git-lfs.github.com/spec/v1'):
            errors.add(f'LFS pointer deployed instead of media: {file.relative_to(PUBLIC)}')

if errors:
    print('\n'.join(sorted(errors)))
    sys.exit(1)

print(
    f'PASS: {len(html_files)} HTML files, {len(index.get("articles", []))} Danish articles, '
    'all language routes/local links/assets, one combined sitemap, and no LFS pointers.'
)
