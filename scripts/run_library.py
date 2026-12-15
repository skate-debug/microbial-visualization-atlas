"""Run the library templates, check their exports and refresh the website previews.

    python scripts/run_library.py                 # every format, Python and R
    python scripts/run_library.py raincloud ecdf  # selected formats
    python scripts/run_library.py --python-only   # skip R
    python scripts/run_library.py --r-only        # skip Python
    python scripts/run_library.py --no-previews   # check only; leave previews untouched
    python scripts/run_library.py --review=DIR    # also copy every PNG to DIR for inspection

Run it with the Python that has the template requirements installed (numpy and
matplotlib, plus scipy, networkx and biopython for some formats). R templates run
through Rscript when it is on the PATH. Each template must write
output/<id>.pdf and output/<id>.png, and Python templates also output/<id>.svg.
The PNG must carry 600-dpi metadata and enough pixels for its stated size.
Warnings that rows were removed, that a glyph was substituted or that NaNs
were produced fail the run, because the figure may have silently lost data.

The preview shown on the website is the Python SVG with its timestamp removed,
so a preview changes only when the figure changes.
"""
from pathlib import Path
import json
import re
import shutil
import struct
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
LIBRARY = ROOT / 'library'
DPI = 600


def png_info(path):
    """Width, height and pixels per metre from a PNG header and its pHYs chunk."""
    data = path.read_bytes()
    if data[:8] != b'\x89PNG\r\n\x1a\n':
        raise ValueError(f'{path.name} is not a PNG file')
    width, height = struct.unpack('>II', data[16:24])
    ppm = None
    pos = 8
    while pos < len(data):
        length, tag = struct.unpack('>I4s', data[pos:pos + 8])
        if tag == b'pHYs':
            x, y, unit = struct.unpack('>IIB', data[pos + 8:pos + 17])
            ppm = x if unit == 1 else None
        if tag == b'IDAT':
            break
        pos += 12 + length
    return width, height, ppm


def check_outputs(fmt, language, folder):
    expected = ['pdf', 'png'] + (['svg'] if language == 'python' else [])
    out = folder / 'output'
    for ext in expected:
        path = out / f"{fmt['id']}.{ext}"
        if not path.is_file() or path.stat().st_size < 500:
            raise AssertionError(f'{language}: missing or empty {path.name}')
    width_mm, height_mm = fmt['size_mm']
    width, height, ppm = png_info(out / f"{fmt['id']}.png")
    dpi = round(ppm * 0.0254) if ppm else None
    if dpi != DPI:
        raise AssertionError(f'{language}: PNG declares {dpi} dpi, expected {DPI}')
    target = round(width_mm / 25.4 * DPI)
    if abs(width - target) > 3:
        raise AssertionError(f'{language}: PNG is {width} px wide, expected about {target} px for {width_mm} mm at {DPI} dpi')
    target_h = round(height_mm / 25.4 * DPI)
    if abs(height - target_h) > 3:
        raise AssertionError(f'{language}: PNG is {height} px tall, expected about {target_h} px for {height_mm} mm at {DPI} dpi')
    if language == 'python':
        text = (out / f"{fmt['id']}.svg").read_text(encoding='utf-8')
        if re.search(r'\b(NaN|nan|inf)\b', text):
            raise AssertionError('python: SVG contains non-finite coordinates')


def write_preview(fmt, folder):
    svg = (folder / 'output' / f"{fmt['id']}.svg").read_text(encoding='utf-8')
    svg = re.sub(r'\s*<metadata>.*?</metadata>', '', svg, flags=re.S)
    (LIBRARY / fmt['id'] / 'preview.svg').write_text(svg, encoding='utf-8')


def run(fmt, language, previews, review=None):
    """Work in a clean directory, leaving researchers' own output files alone."""
    with tempfile.TemporaryDirectory(prefix='atlas-template-') as temp:
        folder = Path(temp)
        for name in ['plot.py', 'plot.R', *fmt['files']]:
            shutil.copy2(LIBRARY / fmt['id'] / name, folder / name)
        return run_in_folder(fmt, language, previews, review, folder)


def run_in_folder(fmt, language, previews, review, folder):
    script = folder / ('plot.py' if language == 'python' else 'plot.R')
    command = [sys.executable, script.name] if language == 'python' else ['Rscript', script.name]
    result = subprocess.run(command, cwd=folder, capture_output=True, text=True, timeout=300)
    if result.returncode:
        raise AssertionError(f'{language}: exited with {result.returncode}\n{result.stderr[-2500:]}')
    dropped = re.findall(r'Removed \d+ rows? containing[^\n]*|substituted for [^\n]*|NaNs produced', result.stderr)
    if dropped:
        raise AssertionError(f'{language}: the figure may have lost data or characters: {dropped[0]}')
    noisy = [line for line in result.stderr.splitlines() if re.search(r'warning', line, re.I)]
    check_outputs(fmt, language, folder)
    if language == 'python' and previews:
        write_preview(fmt, folder)
    if review:
        review.mkdir(parents=True, exist_ok=True)
        shutil.copy2(folder / 'output' / f"{fmt['id']}.png", review / f"{fmt['id']}-{language}.png")
    return noisy


def main(argv):
    flags = {a for a in argv if a.startswith('--')}
    wanted = [a for a in argv if not a.startswith('--')]
    formats = json.loads((ROOT / 'data/formats.json').read_text(encoding='utf-8'))['formats']
    known = {f['id'] for f in formats}
    unknown = [w for w in wanted if w not in known]
    if unknown:
        raise SystemExit(f'Unknown format id(s): {", ".join(unknown)}')
    selected = [f for f in formats if not wanted or f['id'] in wanted]
    languages = [l for l in ['python', 'r'] if not (l == 'python' and '--r-only' in flags) and not (l == 'r' and '--python-only' in flags)]
    if 'r' in languages and not shutil.which('Rscript'):
        print('Rscript not found: skipping R templates.')
        languages.remove('r')
    review = next((Path(a.split('=', 1)[1]) for a in flags if a.startswith('--review=')), None)
    failures = []
    for fmt in selected:
        for language in languages:
            try:
                warnings = run(fmt, language, '--no-previews' not in flags, review)
                note = f"  ({len(warnings)} warning line{'s' if len(warnings) != 1 else ''})" if warnings else ''
                print(f"ok    {fmt['id']:<20} {language}{note}")
                for line in warnings[:4]:
                    print('        ' + line[:160])
            except Exception as error:  # report every failure, then exit non-zero
                failures.append(fmt['id'])
                print(f"FAIL  {fmt['id']:<20} {language}\n        " + str(error).replace('\n', '\n        '))
    total = len(selected) * len(languages)
    print(f'{total - len(failures)} of {total} template runs passed.')
    return 1 if failures else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
