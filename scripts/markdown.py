"""A small Markdown renderer for the guide pages, using only the standard library.

It covers what the skill files use: YAML front matter, ATX headings, paragraphs,
nested ordered and unordered lists, GitHub-style tables, fenced code blocks,
inline code, emphasis and links. Headings get stable ids for a table of
contents. It is not a general Markdown implementation.
"""
from html import escape
import re

INLINE_CODE = re.compile(r'`([^`]+)`')
LINK = re.compile(r'\[([^\]]+)\]\(([^)\s]+)\)')
BOLD = re.compile(r'\*\*(.+?)\*\*')
ITALIC = re.compile(r'(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])')
LIST_ITEM = re.compile(r'^(\s*)([-*]|\d+\.)\s+(.*)$')


def front_matter(text):
    """Split simple YAML front matter (key: value or key: "value") from the body."""
    meta = {}
    if text.startswith('---\n'):
        end = text.index('\n---', 4)
        for line in text[4:end].splitlines():
            if ':' in line:
                key, value = line.split(':', 1)
                meta[key.strip()] = value.strip().strip('"')
        text = text[end + 4:].lstrip('\n')
    return meta, text


def slug(text, used):
    base = re.sub(r'[^a-z0-9\u4e00-\u9fff]+', '-', re.sub(r'<[^>]+>', '', text).lower()).strip('-') or 'section'
    candidate, n = base, 2
    while candidate in used:
        candidate, n = f'{base}-{n}', n + 1
    used.add(candidate)
    return candidate


def inline(text, link_map=None):
    """Escape text, then apply code, links, bold and italic."""
    codes = []

    def keep_code(m):
        codes.append(f'<code>{escape(m.group(1))}</code>')
        return f'\x00{len(codes) - 1}\x00'

    text = INLINE_CODE.sub(keep_code, text)
    links = []

    def keep_link(m):
        label, href = m.group(1), m.group(2)
        if link_map:
            href = link_map(href)
        external = href.startswith(('http://', 'https://'))
        attrs = ' target="_blank" rel="noopener noreferrer"' if external else ''
        links.append((label, f'<a href="{escape(href, quote=True)}"{attrs}>', '</a>'))
        return f'\x01{len(links) - 1}\x01'

    text = LINK.sub(keep_link, text)
    text = escape(text, quote=False)
    text = BOLD.sub(r'<strong>\1</strong>', text)
    text = ITALIC.sub(r'<em>\1</em>', text)
    text = re.sub('\x01(\\d+)\x01', lambda m: (lambda l: l[1] + inline(l[0]) + l[2])(links[int(m.group(1))]), text)
    return re.sub('\x00(\\d+)\x00', lambda m: codes[int(m.group(1))], text)


def table(lines, link_map):
    def cells(line):
        line = line.strip().strip('|')
        parts, current, escaped = [], '', False
        for ch in line:
            if ch == '\\' and not escaped:
                escaped = True
                continue
            if ch == '|' and not escaped:
                parts.append(current)
                current = ''
            else:
                current += ('\\' + ch if escaped and ch != '|' else ch)
            escaped = False
        parts.append(current)
        return [p.strip() for p in parts]

    head = cells(lines[0])
    body = [cells(l) for l in lines[2:]]
    out = ['<div class="table-wrap"><table><thead><tr>']
    out += [f'<th scope="col">{inline(h, link_map)}</th>' for h in head]
    out.append('</tr></thead><tbody>')
    for row in body:
        out.append('<tr>' + ''.join(f'<td>{inline(c, link_map)}</td>' for c in row) + '</tr>')
    out.append('</tbody></table></div>')
    return ''.join(out)


def list_block(lines, link_map):
    """Render list lines (blank lines kept as '') as nested HTML lists.

    A deeper indent opens a list inside the open item; an indented line that
    is not an item continues the item it belongs to, as a new paragraph when a
    blank line came before it.
    """
    html, stack, blank = [], [], False  # stack holds (indent, tag)
    for line in lines:
        if not line.strip():
            blank = True
            continue
        m = LIST_ITEM.match(line)
        if not m:
            indent = len(line) - len(line.lstrip())
            while len(stack) > 1 and indent <= stack[-1][0]:
                html.append(f'</li></{stack.pop()[1]}>')
            text = inline(line.strip(), link_map)
            html.append(f'<p>{text}</p>' if blank else ' ' + text)
            blank = False
            continue
        indent, marker, text = len(m.group(1)), m.group(2), m.group(3)
        tag = 'ol' if marker[0].isdigit() else 'ul'
        start = f' start="{marker[:-1]}"' if tag == 'ol' and marker != '1.' else ''
        if stack and indent > stack[-1][0]:
            stack.append((indent, tag))
            html.append(f'<{tag}{start}>')
        else:
            while stack and indent < stack[-1][0]:
                html.append(f'</li></{stack.pop()[1]}>')
            if stack:
                html.append('</li>')
            else:
                stack.append((indent, tag))
                html.append(f'<{tag}{start}>')
        html.append(f'<li>{inline(text, link_map)}')
        blank = False
    while stack:
        html.append(f'</li></{stack.pop()[1]}>')
    return ''.join(html)


def render(text, link_map=None, heading_offset=0, used_ids=None):
    """Return (html, headings) for a Markdown body. Headings are (level, id, text)."""
    used = used_ids if used_ids is not None else set()
    lines = text.splitlines()
    out, headings, i = [], [], 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        if line.startswith('```'):
            j = i + 1
            while j < len(lines) and not lines[j].startswith('```'):
                j += 1
            out.append('<pre><code>' + escape('\n'.join(lines[i + 1:j])) + '</code></pre>')
            i = j + 1
            continue
        m = re.match(r'^(#{1,6})\s+(.*)$', line)
        if m:
            level = min(6, len(m.group(1)) + heading_offset)
            content = inline(m.group(2), link_map)
            hid = slug(content, used)
            headings.append((level, hid, re.sub(r'<[^>]+>', '', content)))
            out.append(f'<h{level} id="{hid}">{content}</h{level}>')
            i += 1
            continue
        if line.lstrip().startswith('|') and i + 1 < len(lines) and re.match(r'^\s*\|?\s*:?-{3,}', lines[i + 1]):
            j = i
            while j < len(lines) and lines[j].lstrip().startswith('|'):
                j += 1
            out.append(table(lines[i:j], link_map))
            i = j
            continue
        if LIST_ITEM.match(line):
            j = i
            while j < len(lines):
                if lines[j].strip() and (LIST_ITEM.match(lines[j]) or lines[j].startswith('  ')):
                    j += 1
                elif not lines[j].strip() and j + 1 < len(lines) and lines[j + 1].startswith('  ') and lines[j + 1].strip():
                    j += 1  # a blank line followed by indented content stays in the list
                else:
                    break
            out.append(list_block(lines[i:j], link_map))
            i = j
            continue
        j = i
        while j < len(lines) and lines[j].strip() and not re.match(r'^(#{1,6}\s|```|\s*\|)', lines[j]) and not LIST_ITEM.match(lines[j]):
            j += 1
        out.append('<p>' + inline(' '.join(l.strip() for l in lines[i:j]), link_map) + '</p>')
        i = j
    return '\n'.join(out), headings
