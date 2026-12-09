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
    'da/index.html', 'en/index.html',
    'da/find-os/index.html', 'en/find-os/index.html',
    'da/t-shirts/index.html', 'en/t-shirts/index.html',
    'da/kitchenscale/index.html', 'en/kitchenscale/index.html',
    'da/sponsorat/kabi/index.html', 'en/sponsorat/kabi/index.html',
    'da/index.json', 'da/wordpress-ids.json', 'da/index.xml',
    'sitemap.xml',
):
    require_file(route)

for route in (
    'find-os/index.html', 'kitchenscale/index.html', 'sponsorat/kabi/index.html',
    'author/jbr/index.html', 'category/events/index.html', 'tag/arduino/index.html',
    'en/index.json', 'en/wordpress-ids.json', 'en/index.xml',
    'da/sitemap.xml', 'en/sitemap.xml',
):
    if (PUBLIC / route).exists():
        errors.add(f'Unexpected unprefixed or duplicate output: /{route}')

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
            if not path.startswith(('/da/', '/en/')):
                errors.add(f'Sitemap URL is not language-prefixed: {url}')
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
    # The static root chooser shares the filename with Hugo's language homes.
    if relative.as_posix() == 'index.html':
        continue
    for lang in ('da', 'en'):
        if (PUBLIC / lang / relative).exists():
            errors.add(f'Shared static file duplicated under /{lang}/: {relative}')

# The only non-HTML files in a language tree are the one Danish data/feed set.
allowed_non_html = {
    'da/index.json', 'da/wordpress-ids.json', 'da/index.xml',
}
for lang in ('da', 'en'):
    for path in (PUBLIC / lang).rglob('*'):
        if path.is_file() and path.suffix.lower() != '.html':
            relative = path.relative_to(PUBLIC).as_posix()
            if relative not in allowed_non_html:
                errors.add(f'Unexpected non-HTML language output: {relative}')

html_files = list(PUBLIC.rglob('*.html'))
for path in html_files:
    Links(path).feed(path.read_text())

report = json.loads((ROOT / 'migration/report.json').read_text())
duplicate_ids = set()
for source in (ROOT / 'migration/duplicates').glob('*.html'):
    front, _ = json.JSONDecoder().raw_decode(source.read_text())
    if front.get('wordpress_id'):
        duplicate_ids.add(front['wordpress_id'])

published_urls = set()
for page in report['pages']:
    url = unquote(page['url']).strip('/')
    if page['published']:
        if page.get('id') in duplicate_ids:
            for lang in ('da', 'en'):
                if (PUBLIC / lang / url / 'index.html').exists():
                    errors.add(f'Duplicate WordPress page was built: /{lang}/{url}/')
            continue
        published_urls.add('/' + url + '/')
        path = PUBLIC / 'da' / url / 'index.html'
        if not path.is_file():
            errors.add(f'Migrated Danish page not built: /da/{url}/')
        old_path = PUBLIC / url / 'index.html'
        if old_path.exists():
            errors.add(f'Old unprefixed page route still exists: /{url}/')

# Imported non-public records must never enter the deployable content tree.
for source in (ROOT / 'content').rglob('*.html'):
    front, _ = json.JSONDecoder().raw_decode(source.read_text())
    if front.get('wordpress_id') and front.get('wordpress_status') != 'publish':
        errors.add(f'Non-published WordPress record in content: {source.relative_to(ROOT)}')

# The sponsor index is a new published section; do not mistake it for an old WP record.
published_urls.add('/sponsorer/')
for page in report['pages']:
    url = unquote(page['url']).strip('/')
    if not page['published'] and '/' + url + '/' not in published_urls:
        if (PUBLIC / 'da' / url / 'index.html').exists():
            errors.add(f'Unpublished WordPress record was built: /da/{url}/')

index_path = PUBLIC / 'da/index.json'
index = {}
if index_path.is_file():
    index = json.loads(index_path.read_text())
    urls = [article['url'] for article in index['articles']]
    if any(not url.startswith('/da/') for url in urls):
        errors.add('Danish JSON contains a non-Danish article URL')
    duplicate_url = '/da/floppy-disks-the-best-tv-remote-for-kids-2/'
    if any(article['url'] == duplicate_url for article in index['articles']):
        errors.add('Duplicate Floppy Disks article is still indexed')
    for lang in ('da', 'en'):
        if (PUBLIC / lang / duplicate_url.lstrip('/').replace('da/', '') / 'index.html').exists():
            errors.add(f'Duplicate Floppy Disks page should not be published under /{lang}/')
else:
    errors.add('Missing /da/index.json')

# A few representative cards must stay inside their own language tree.
for lang, section in (('da', 'artikler'), ('en', 'artikler'), ('da', 'sponsorer'), ('en', 'sponsorer')):
    path = PUBLIC / lang / section / 'index.html'
    if not path.is_file():
        errors.add(f'Missing listing page: /{lang}/{section}/')
        continue
    cards = CardLinks()
    cards.feed(path.read_text())
    if not cards.finished:
        errors.add(f'No card found on /{lang}/{section}/')
        continue
    for href in cards.hrefs:
        if href.startswith('/') and not href.startswith(f'/{lang}/'):
            errors.add(f'Card on /{lang}/{section}/ links outside its language: {href}')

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
