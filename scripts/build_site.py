"""Build the static GitHub Pages site in dist/, using only Python's standard library.

Validates every cross-reference in data/ first, then assembles the home page,
the three guide pages (rendered from skills/), the format library files and
the downloads.
"""
from html import escape
from pathlib import Path
import ast
import hashlib
import json
import re
import shutil
import sys
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from markdown import front_matter, render  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'website'
DEST = ROOT / 'dist'
CHECKLIST_HEADINGS = re.compile(r'^(Final audit|Final review|Final audit and delivery)$')
ZIP_TIME = (2026, 1, 1, 0, 0, 0)


def load(name):
    return json.loads((ROOT / 'data' / name).read_text(encoding='utf-8'))


def template_files(f):
    return ['plot.py', 'plot.R', 'preview.svg', 'README.md', *f['files']]


def check_packages(folder, f):
    """Catch undeclared third-party imports before a template gets published."""
    tree = ast.parse((folder / 'plot.py').read_text(encoding='utf-8'))
    imports = {n.module.split('.')[0] for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.module}
    imports.update(a.name.split('.')[0] for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names)
    python = {'biopython' if p == 'Bio' else p for p in imports - sys.stdlib_module_names}
    code = re.sub(r'#.*', '', (folder / 'plot.R').read_text(encoding='utf-8'))
    r = set(re.findall(r'\b(?:library|require|requireNamespace)\(\s*["\']?([\w.]+)', code))
    r.update(re.findall(r'\b([\w.]+)::', code))
    for lang, packages in [('python', python), ('r', r - {'tools', 'grid', 'base', 'stats', 'utils'})]:
        for pkg in sorted(packages - set(f['requires'][lang])):
            yield f"{f['id']}: {pkg} missing from requires.{lang}"


def validate(site, catalogue, references, library):
    problems = []
    ids = [e['id'] for e in catalogue['entries']]
    if len(set(ids)) != len(ids):
        problems.append('Catalogue IDs must be unique.')
    reference_ids = {r['id'] for r in references}
    if len(reference_ids) != len(references):
        problems.append('Reference IDs must be unique.')
    formats = library['formats']
    format_ids = [f['id'] for f in formats]
    if len(set(format_ids)) != len(format_ids):
        problems.append('Format IDs must be unique.')
    structures = {s['id'] for s in library['structures']}
    fields = {f['id'] for f in library['fields']}
    for e in catalogue['entries']:
        problems += [f"{e['id']}: unknown reference {r['id']}" for r in e['references'] if r['id'] not in reference_ids]
        problems += [f"{e['id']}: unknown format {f}" for f in e.get('formats', []) if f not in format_ids]
    for f in formats:
        where = ROOT / 'library' / f['id']
        if f['structure'] not in structures:
            problems.append(f"{f['id']}: unknown structure {f['structure']}")
        problems += [f"{f['id']}: unknown field {x}" for x in f['fields'] if x != 'all' and x not in fields]
        problems += [f"{f['id']}: unknown related format {x}" for x in f['related'] if x not in format_ids]
        problems += [f"{f['id']}: unknown reference {r['id']}" for r in f['references'] if r['id'] not in reference_ids]
        problems += [f"{f['id']}: missing library/{f['id']}/{name}" for name in template_files(f)
                     if not (where / name).is_file()]
        if all((where / name).is_file() for name in ('plot.py', 'plot.R')):
            problems.extend(check_packages(where, f))
        if not (isinstance(f['size_mm'], list) and len(f['size_mm']) == 2 and all(isinstance(v, (int, float)) and v > 0 for v in f['size_mm'])):
            problems.append(f"{f['id']}: size_mm must be [width, height] in millimetres")
        for key in ('question', 'summary', 'use_when', 'avoid_when'):
            if not f.get(key):
                problems.append(f"{f['id']}: missing {key}")
        if len(f['pitfalls']) < 2 or len(f['caption']) < 2:
            problems.append(f"{f['id']}: needs at least two pitfalls and two caption checks")
    core = (SOURCE / 'catalogue-core.js').read_text(encoding='utf-8')
    for name, value in (('SITE_URL', site['site_url']), ('REPO_URL', site['repo_url'])):
        if f"export const {name}='{value}';" not in core:
            problems.append(f'website/catalogue-core.js: {name} must equal data/site.json ({value})')
    for g in site['guides']:
        if not (ROOT / 'skills' / g['skill'] / 'SKILL.md').is_file():
            problems.append(f"guide {g['path']}: missing skills/{g['skill']}/SKILL.md")
    if problems:
        raise SystemExit('Build stopped:\n  ' + '\n  '.join(problems))


def fill(template, values):
    """Replace {{key}} placeholders; fail on any left unfilled."""
    out = re.sub(r'\{\{(\w+)\}\}', lambda m: str(values[m.group(1)]) if m.group(1) in values else m.group(0), template)
    left = sorted(set(re.findall(r'\{\{(\w+)\}\}', out)))
    if left:
        raise SystemExit(f'Unfilled placeholders: {", ".join(left)}')
    return out


def page(template, values, current=''):
    header = (SOURCE / 'partials/header.html').read_text(encoding='utf-8')
    footer = (SOURCE / 'partials/footer.html').read_text(encoding='utf-8')
    html = template.replace('<!--#header-->', header).replace('<!--#footer-->', footer)
    marks = {f'current_{key}': ' aria-current="page"' if key == current else '' for key in ('library', 'assess', 'visualize', 'write')}
    return fill(html, {**values, **marks, 'home': '../' if current else ''})


# Line icons for the guide cards, drawn stroke by stroke when a card scrolls into view.
GUIDE_ICONS = {
    'assess': '<circle cx="13.5" cy="13.5" r="8.5"/><path d="m20 20 7.5 7.5"/><path d="m9.5 13.8 2.8 2.8 5-5.6"/>',
    'visualize': '<path d="M5 4.5V27h23"/><path d="m9 21 5.5-6.5 4.5 3.5 7.5-10"/><circle cx="26.5" cy="8" r="1.8"/>',
    'write': '<path d="M5.5 27h10"/><path d="m8.5 20.5 14-14 4 4-14 14-5.5 1.5z"/><path d="m19.5 9.5 4 4"/>',
}


def guide_cards(site):
    cards = []
    for i, g in enumerate(site['guides']):
        paths = GUIDE_ICONS.get(g['path'], '').replace('/>', ' pathLength="1"/>')
        icon = (f'<svg class="guide-icon" viewBox="0 0 32 32" width="30" height="30" aria-hidden="true">{paths}</svg>'
                if paths else '')
        cards.append(f'''        <a class="guide-card" href="./{g['path']}/" data-reveal style="--reveal-delay:{i * 0.09:.2f}s"><div class="guide-card-top"><span class="guide-card-number">{g['number']}</span><span class="guide-card-verb">{icon}{escape(g['verb'])}</span></div><h3>{g['heading']}</h3><p>{escape(g['card'])}</p><span class="guide-card-link">Read the {escape(g['title'].lower())} guide</span></a>''')
    return '\n'.join(cards)


def mark_checklists(html):
    """Give the first list after a final-audit heading the checklist class."""
    def repl(m):
        return m.group(1) + m.group(2).replace('<ul>', '<ul class="checklist">', 1)
    return re.sub(r'(<h2 id="[^"]+">(?:Final audit|Final review|Final audit and delivery)</h2>)(.*?<ul>)', repl, html, flags=re.S)


def guide_page(g, site, values):
    folder = ROOT / 'skills' / g['skill']
    meta, body = front_matter((folder / 'SKILL.md').read_text(encoding='utf-8'))
    body = re.sub(r'^# .*\n', '', body, count=1)
    ref_files = sorted((folder / 'references').glob('*.md'))
    linked = re.findall(r'\]\(references/([\w-]+)\.md\)', body)
    ordered = [folder / 'references' / f'{n}.md' for n in dict.fromkeys(linked) if (folder / 'references' / f'{n}.md').exists()]
    ordered += [p for p in ref_files if p not in ordered]
    repo_base = f"{site['repo_url']}/blob/main/skills/{g['skill']}/"

    def link_map(href):
        m = re.match(r'^(?:\.\./)?(?:references/)?([\w-]+)\.md(#.*)?$', href)
        if m and (folder / 'references' / f'{m.group(1)}.md').exists():
            return f'#ref-{m.group(1)}'
        if href.startswith(site['site_url']):
            return '../' + href[len(site['site_url']):]   # keep links to the atlas inside the site
        if href.startswith(('http://', 'https://', '#', 'mailto:')):
            return href
        return repo_base + href

    used = {f'ref-{p.stem}' for p in ordered}
    main_html, heads = render(body, link_map, used_ids=used)
    toc = ['<ol>'] + [f'<li><a href="#{hid}">{escape(text)}</a></li>' for level, hid, text in heads if level == 2]
    sections = []
    if ordered:
        toc.append('<li class="toc-group">References</li>')
    for p in ordered:
        _, text = front_matter(p.read_text(encoding='utf-8'))
        title_match = re.match(r'^# (.*)\n', text)
        title = title_match.group(1) if title_match else p.stem.replace('-', ' ').capitalize()
        text = text[title_match.end():] if title_match else text
        ref_html, _ = render(text, link_map, heading_offset=1, used_ids=used)
        sections.append(f'<section class="reference-section" id="ref-{p.stem}" aria-labelledby="ref-{p.stem}-title"><p class="reference-label">Reference</p><h2 id="ref-{p.stem}-title">{escape(title)}</h2>\n{ref_html}\n</section>')
        toc.append(f'<li><a href="#ref-{p.stem}">{escape(title)}</a></li>')
    toc.append('</ol>')
    siblings = [f'<a href="../{o["path"]}/">{escape(o["verb"])}: {escape(o["title"].lower())}</a>' for o in site['guides'] if o is not g]
    siblings.append('<a href="../#library">The format library</a>')
    template = (SOURCE / 'templates/guide.html').read_text(encoding='utf-8')
    html = page(template, {**values, 'root': '../', 'title': g['title'], 'description': escape(meta.get('description', g['lead']), quote=True),
                           'canonical': f"{site['site_url']}{g['path']}/", 'number': g['number'], 'verb_upper': g['verb'].upper(),
                           'heading': g['heading'], 'lead': escape(g['lead']), 'skill': g['skill'], 'toc': '\n        '.join(toc),
                           'body': mark_checklists(main_html) + '\n' + '\n'.join(sections), 'siblings': ''.join(siblings)}, current=g['path'])
    return html


def zip_skill(folder, target, site):
    target.parent.mkdir(parents=True, exist_ok=True)
    notice = (f"# {folder.name}\n\nThis skill is part of the {site['name']}: {site['site_url']}\n"
              f"Source: {site['repo_url']}/tree/main/skills/{folder.name}\n\n"
              'The text is licensed under the Creative Commons Attribution 4.0 International License (CC BY 4.0): '
              'https://creativecommons.org/licenses/by/4.0/\nCredit: Research Visualization Atlas contributors.\n')
    with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED) as z:
        info = zipfile.ZipInfo(f'{folder.name}/NOTICE.md', ZIP_TIME)
        info.compress_type = zipfile.ZIP_DEFLATED
        z.writestr(info, notice)
        for path in sorted(p for p in folder.rglob('*') if p.is_file() and not p.name.startswith('.')):
            info = zipfile.ZipInfo(f'{folder.name}/{path.relative_to(folder).as_posix()}', ZIP_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, path.read_bytes())


def publish_format(f, site):
    """Publish only declared inputs. Make the extracted guide work outside the repo."""
    key = f['id']
    folder = DEST / 'library' / key
    folder.mkdir(parents=True)
    for name in template_files(f):
        shutil.copy2(ROOT / 'library' / key / name, folder / name)
    archive = DEST / 'downloads/formats' / f'{key}.zip'
    archive.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archive, 'w') as z:
        def add(name, data):
            info = zipfile.ZipInfo(f'{key}/{name}', ZIP_TIME)
            z.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED)

        for name in template_files(f):
            if name != 'README.md':
                add(name, (folder / name).read_bytes())
        readme = (folder / 'README.md').read_text(encoding='utf-8')
        readme = re.sub(r'^<!--.*?-->\s*', '', readme)
        readme = readme.replace('../../scripts/', site['repo_url'] + '/blob/main/scripts/')
        readme = readme.replace('../../LICENSE', 'LICENSE')
        readme = re.sub(r'\]\(\.\./([\w-]+)/\)', rf"]({site['site_url']}?format=\1#library)", readme)
        add('README.md', readme)
        for name in ('LICENSE', 'LICENSE-CONTENT.md', 'THIRD_PARTY_NOTICES.md'):
            add(name, (ROOT / name).read_bytes())


def version_assets():
    """Use one deterministic version for pages, ES modules and their data."""
    pages = sorted(DEST.rglob('*.html'))
    modules = sorted(DEST.glob('*.js'))
    styles = sorted(DEST.rglob('*.css'))
    data = sorted((DEST / 'data').glob('*.json'))
    digest = hashlib.sha256()
    for file in [*pages, *modules, *styles, *data]:
        digest.update(file.relative_to(DEST).as_posix().encode())
        digest.update(file.read_bytes())
    suffix = '?v=' + digest.hexdigest()[:12]
    for file in pages + modules:
        # Version local script/style tags and their relative module imports.
        pattern = (r'''(?:src|href)="(?:\.\.?/)[\w./-]+\.(?:js|css)(?=")'''
                   if file.suffix == '.html' else r'''from ['"]\./[\w.-]+\.js(?=['"])''')
        content = re.sub(pattern, lambda match: match[0] + suffix, file.read_text(encoding='utf-8'))
        file.write_text(content, encoding='utf-8')


def build():
    site, catalogue, references, library = load('site.json'), load('catalogue.json'), load('references.json'), load('formats.json')
    validate(site, catalogue, references, library)
    if DEST.is_symlink():
        raise SystemExit('Refusing to replace a symlink at the build destination.')
    if DEST.exists():
        shutil.rmtree(DEST)
    shutil.copytree(SOURCE, DEST, ignore=shutil.ignore_patterns('partials', 'templates', '.DS_Store'))
    shutil.copytree(ROOT / 'data', DEST / 'data', ignore=shutil.ignore_patterns('.DS_Store'))
    for f in library['formats']:
        publish_format(f, site)
    shutil.copy2(ROOT / 'library/README.md', DEST / 'library')

    entries = catalogue['entries']
    counts = {status: sum(e['evidence_status'] == status for e in entries) for status in ('direct', 'adaptation', 'proposal')}
    values = {**{k: v for k, v in site.items() if isinstance(v, str)},
              'formats_count': len(library['formats']), 'recipes_count': len(entries), 'references_count': len(references),
              'direct_count': counts['direct'], 'adaptation_count': counts['adaptation'], 'proposal_count': counts['proposal']}
    (DEST / 'index.html').write_text(page((SOURCE / 'index.html').read_text(encoding='utf-8'),
                                          {**values, 'root': './', 'guide_cards': guide_cards(site)}), encoding='utf-8')
    for g in site['guides']:
        (DEST / g['path']).mkdir()
        (DEST / g['path'] / 'index.html').write_text(guide_page(g, site, values), encoding='utf-8')
        zip_skill(ROOT / 'skills' / g['skill'], DEST / 'downloads/skills' / f"{g['skill']}.zip", site)

    version_assets()
    downloads = DEST / 'downloads'
    for file in (ROOT / 'docs').glob('*.md'):
        shutil.copy2(file, downloads / file.name)
    shutil.copy2(ROOT / 'templates/visualization-recipe.md', downloads)
    (DEST / '.nojekyll').write_text('')
    (DEST / 'robots.txt').write_text(f"User-agent: *\nAllow: /\nSitemap: {site['site_url']}sitemap.xml\n")
    urls = [site['site_url']] + [f"{site['site_url']}{g['path']}/" for g in site['guides']]
    (DEST / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                                      + ''.join(f'<url><loc>{u}</loc></url>' for u in urls) + '</urlset>\n')
    print(f"Built {len(library['formats'])} formats, {len(entries)} recipes, {len(references)} references "
          f"and {len(site['guides'])} guide pages in dist/.")


if __name__ == '__main__':
    build()
