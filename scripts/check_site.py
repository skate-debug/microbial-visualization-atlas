"""Check the built site in dist/: every page, local link, anchor, asset and download."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import json
import re
import zipfile

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'dist'


class Document(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.links, self.headings = [], [], []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            self.ids.append(attrs['id'])
        if tag in ('h1', 'h2'):
            self.headings.append(tag)
        for key in ('href', 'src'):
            if attrs.get(key):
                self.links.append(attrs[key])


def parse(path):
    doc = Document()
    doc.feed(path.read_text(encoding='utf-8'))
    return doc


def check():
    pages = sorted(DIST.rglob('*.html'))
    assert (DIST / 'index.html') in pages, 'Missing index.html'
    docs = {p: parse(p) for p in pages}
    versions = set()
    for doc in docs.values():
        for link in doc.links:
            url = urlsplit(link)
            if not url.scheme and url.path.endswith(('.js', '.css')):
                versions.add(url.query)
    for module in DIST.glob('*.js'):
        for path in re.findall(r'''from ['"](\./[^'"]+)['"]''', module.read_text(encoding='utf-8')):
            url = urlsplit(path)
            assert (DIST / url.path).is_file(), f'{module.name}: missing module {path}'
            versions.add(url.query)
    assert len(versions) == 1 and re.fullmatch(r'v=[0-9a-f]{12}', next(iter(versions))), versions
    checked_links = 0
    for path, doc in docs.items():
        html = path.read_text(encoding='utf-8')
        name = path.relative_to(DIST)
        assert len(set(doc.ids)) == len(doc.ids), f'{name}: duplicate HTML ids'
        assert doc.headings.count('h1') == 1, f'{name}: expected one h1'
        assert 'lang="en"' in html or 'data-language=' in html, f'{name}: missing lang'
        assert not re.search(r'\{\{\w+\}\}|<!--#(header|footer)-->', html), f'{name}: unfilled template placeholder'
        for link in doc.links:
            parsed = urlsplit(link)
            if parsed.scheme or parsed.netloc or link.startswith('mailto:'):
                continue
            checked_links += 1
            if parsed.path:
                target = (path.parent / unquote(parsed.path)).resolve()
                assert target.is_relative_to(DIST.resolve()), f'{name}: link leaves the site: {link}'
                if target.is_dir():
                    target = target / 'index.html'
                assert target.is_file(), f'{name}: missing target {link}'
                if parsed.fragment and target.suffix == '.html':
                    assert parsed.fragment in docs[target].ids, f'{name}: missing anchor {link}'
            elif parsed.fragment:
                assert parsed.fragment in doc.ids, f'{name}: missing anchor {link}'
    for css in DIST.rglob('*.css'):
        for url in re.findall(r'url\([\'"]?([^\)\'\"]+)', css.read_text(encoding='utf-8')):
            if not url.startswith(('http:', 'https:', 'data:')):
                assert (css.parent / url).is_file(), (css, url)

    entries = json.loads((DIST / 'data/catalogue.json').read_text(encoding='utf-8'))['entries']
    references = json.loads((DIST / 'data/references.json').read_text(encoding='utf-8'))
    library = json.loads((DIST / 'data/formats.json').read_text(encoding='utf-8'))
    site = json.loads((DIST / 'data/site.json').read_text(encoding='utf-8'))
    i18n = json.loads((DIST / 'data/i18n.zh-CN.json').read_text(encoding='utf-8'))
    assert i18n.get('ui', {}).get('nav_library') == '图库', 'Chinese UI pack is missing navigation'
    assert (DIST / 'i18n.js').is_file(), 'missing i18n.js'
    refs = {r['id'] for r in references}
    format_ids = {f['id'] for f in library['formats']}
    assert len(entries) == len({e['id'] for e in entries})
    assert all(e['evidence_status'] in ('direct', 'adaptation', 'proposal') for e in entries)
    assert all(r['id'] in refs for e in entries for r in e['references'])
    assert all(f in format_ids for e in entries for f in e.get('formats', []))
    for f in library['formats']:
        folder = DIST / 'library' / f['id']
        for file in ['plot.py', 'plot.R', 'preview.svg', *f['files']]:
            assert (folder / file).is_file(), f'missing library/{f["id"]}/{file}'
        assert '<svg' in (folder / 'preview.svg').read_text(encoding='utf-8')[:400], f'{f["id"]}: preview is not SVG'
        assert not (folder / 'output').exists(), f'{f["id"]}: template output was published'
        files = {'plot.py', 'plot.R', 'preview.svg', *f['files']}
        assert {p.name for p in folder.iterdir()} == files | {'README.md'}, f'{folder}: unexpected files'
        expected = files | {'README.md', 'LICENSE', 'LICENSE-CONTENT.md', 'THIRD_PARTY_NOTICES.md'}
        archive = DIST / 'downloads/formats' / f"{f['id']}.zip"
        prefix = f['id'] + '/'
        with zipfile.ZipFile(archive) as z:
            assert z.testzip() is None, f'{archive.name}: corrupt archive'
            assert sorted(z.namelist()) == sorted(prefix + name for name in expected), archive.name
            for name in files:
                assert z.read(prefix + name) == (folder / name).read_bytes(), (archive.name, name)
            guide = z.read(prefix + 'README.md').decode('utf-8')
            assert '](../' not in guide and f['name'] in guide, f'{archive.name}: incomplete guide'
    for g in site['guides']:
        archive = DIST / 'downloads/skills' / f"{g['skill']}.zip"
        with zipfile.ZipFile(archive) as z:
            names = z.namelist()
        assert f"{g['skill']}/SKILL.md" in names, f'{archive.name}: SKILL.md must sit in a folder named after the skill'
        text = (ROOT / 'skills' / g['skill'] / 'SKILL.md').read_text(encoding='utf-8')
        assert re.search(rf'^name: {re.escape(g["skill"])}$', text, re.M), f'{g["skill"]}: front matter name must match its folder'
    assert not any(p.name.startswith('.env') for p in DIST.rglob('*'))
    assert not (DIST / '.git').exists()
    print(f'Site checks passed: {len(pages)} pages, {checked_links} local links, {len(library["formats"])} format archives, '
          f'{len(entries)} recipes, {len(references)} references and {len(site["guides"])} skill downloads.')


if __name__ == '__main__':
    check()
