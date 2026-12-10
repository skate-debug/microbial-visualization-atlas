"""Generate the synthetic example data used by the library templates.

Every table is simulated with a fixed seed, so rerunning this script
reproduces the files byte for byte. The values illustrate the shape of
each format's input; they are not measurements and support no scientific
conclusion. Run from the repository root:

    python3 scripts/make_library_data.py

Uses only the Python standard library.
"""
from pathlib import Path
import csv
import datetime
import math
import random
import struct
import zlib

ROOT = Path(__file__).resolve().parents[1]
LIBRARY = ROOT / 'library'


def rng(name):
    """A separate, stable random stream for each format."""
    return random.Random(sum(ord(c) * 131 ** i for i, c in enumerate(name)) % 2**32)


def write_csv(folder, name, header, rows):
    path = LIBRARY / folder / name
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(header)
        w.writerows(rows)


def r(x, n=3):
    return round(x, n)


# Distributions -------------------------------------------------------------

def raincloud():
    g = rng('raincloud')
    rows = []
    for _ in range(40):
        rows.append(['Control', r(g.gauss(3.0, 0.35), 2)])
    for _ in range(40):
        rows.append(['Low salt', r(g.lognormvariate(math.log(3.3), 0.16), 2)])
    for i in range(40):  # two subpopulations: invisible in a mean and error bar
        rows.append(['High salt', r(g.gauss(2.4, 0.22) if i % 5 < 3 else g.gauss(4.1, 0.3), 2)])
    write_csv('raincloud', 'data.csv', ['group', 'value'], rows)


def histogram():
    g = rng('histogram')
    rows = [[r(g.lognormvariate(math.log(42), 0.22), 1)] for _ in range(380)]
    rows += [[r(g.gauss(95, 9), 1)] for _ in range(20)]  # a small aggregate population
    g.shuffle(rows)
    write_csv('histogram', 'data.csv', ['diameter_nm'], rows)


def ecdf():
    g = rng('ecdf')
    rows = []
    for run, median, spread in [('Run 1', 8.0, 0.55), ('Run 2', 12.0, 0.75), ('Run 3', 6.5, 0.4)]:
        rows += [[run, r(g.lognormvariate(math.log(median), spread), 2)] for _ in range(300)]
    write_csv('ecdf', 'data.csv', ['group', 'value'], rows)


# Comparisons ---------------------------------------------------------------

def interval_plot():
    terms = [('Temperature', 0.42, 0.10), ('pH', 0.31, 0.12), ('Organic carbon', 0.18, 0.09),
             ('Nitrate', 0.06, 0.11), ('Phosphate', -0.04, 0.13), ('Distance to shore', -0.12, 0.08),
             ('Salinity', -0.21, 0.10), ('Depth', -0.35, 0.11)]
    rows = [[t, e, r(e - 1.96 * s), r(e + 1.96 * s)] for t, e, s in terms]
    write_csv('interval-plot', 'data.csv', ['term', 'estimate', 'lower', 'upper'], rows)


def volcano():
    g = rng('volcano')
    rows = []
    for i in range(1, 2001):
        if i <= 60:
            lfc, p = abs(g.gauss(2.0, 0.8)) + 0.4, 10 ** -g.uniform(2.5, 14)
        elif i <= 110:
            lfc, p = -(abs(g.gauss(1.8, 0.7)) + 0.4), 10 ** -g.uniform(2.5, 12)
        else:
            lfc, p = g.gauss(0, 0.35), g.uniform(0.0005, 1)
        rows.append([f'gene_{i:04d}', r(lfc), f'{min(1.0, p):.3g}'])
    g.shuffle(rows)
    write_csv('volcano', 'data.csv', ['feature', 'log2_fold_change', 'adjusted_p'], rows)


# Relationships -------------------------------------------------------------

def scatter_fit():
    g = rng('scatter-fit')
    rows = []
    for i in range(1, 61):
        log_mass = g.uniform(0.3, 5.7)
        log_rate = math.log10(0.02) + 0.74 * log_mass + g.gauss(0, 0.13)
        rows.append([f'species_{i:02d}', f'{10 ** log_mass:.4g}', f'{10 ** log_rate:.4g}'])
    write_csv('scatter-fit', 'data.csv', ['species', 'body_mass_g', 'metabolic_rate_w'], rows)


def correlation_matrix():
    g = rng('correlation-matrix')
    rows = []
    for i in range(1, 61):
        depth = g.uniform(2, 200)
        z = depth / 200
        season = g.gauss(0, 1)
        temperature = 24 - 12 * z + 1.5 * season + g.gauss(0, 0.8)
        salinity = 33.5 + 1.2 * z + g.gauss(0, 0.25)
        oxygen = 7.8 - 3.5 * z + 0.4 * season + g.gauss(0, 0.45)
        nitrate = 1 + 18 * z ** 1.3 + g.gauss(0, 1.6)
        chlorophyll = max(0.05, 2.2 * math.exp(-((depth - 40) / 35) ** 2) + 0.3 * season + g.gauss(0, 0.25))
        ph = 8.15 - 0.25 * z + 0.03 * season + g.gauss(0, 0.03)
        rows.append([f'S{i:02d}', r(depth, 1), r(temperature, 2), r(salinity, 2), r(ph, 3), r(oxygen, 2),
                     r(max(0.0, nitrate), 2), r(chlorophyll, 2)])
    write_csv('correlation-matrix', 'data.csv',
              ['sample', 'depth_m', 'temperature_c', 'salinity_psu', 'ph', 'oxygen_mg_l', 'nitrate_umol_l', 'chlorophyll_ug_l'], rows)


# Composition ---------------------------------------------------------------

TAXA = ['Pseudomonadota', 'Actinomycetota', 'Bacteroidota', 'Acidobacteriota', 'Chloroflexota', 'Bacillota']


def stacked_bars():
    g = rng('stacked-bars')
    profile = {'Soil': [16, 22, 8, 18, 10, 7, 19], 'Sediment': [24, 6, 12, 5, 21, 9, 23], 'Water': [42, 14, 26, 2, 3, 4, 9]}
    rows = []
    n = 0
    for habitat, alpha in profile.items():
        for _ in range(4):
            n += 1
            draws = [g.gammavariate(a * 1.5, 1) for a in alpha]
            total = sum(draws)
            for taxon, d in zip(TAXA + ['Other'], draws):
                rows.append([f'S{n:02d}', habitat, taxon, r(d / total, 4)])
    write_csv('stacked-bars', 'data.csv', ['sample', 'habitat', 'taxon', 'relative_abundance'], rows)


# Hierarchy -----------------------------------------------------------------

def phylogeny():
    g = rng('phylogeny')
    nodes = [{'name': f'MAG{i:02d}', 'children': [], 'height': 0.0} for i in range(1, 17)]
    height = 0.0
    while len(nodes) > 1:
        k = len(nodes)
        height += g.expovariate(k * (k - 1) / 2) * 0.6
        a, b = g.sample(range(k), 2)
        pair = [nodes[a], nodes[b]]
        nodes = [n for i, n in enumerate(nodes) if i not in (a, b)]
        nodes.append({'name': '', 'children': pair, 'height': height})
    root = nodes[0]

    def newick(node, parent_height):
        length = parent_height - node['height']
        jitter = 1 + g.uniform(-0.12, 0.12) if not node['children'] else 1
        label = '(' + ','.join(newick(c, node['height']) for c in node['children']) + ')' if node['children'] else node['name']
        return f'{label}:{length * jitter:.4f}'

    text = '(' + ','.join(newick(c, root['height']) for c in root['children']) + ');\n'
    (LIBRARY / 'phylogeny').mkdir(parents=True, exist_ok=True)
    (LIBRARY / 'phylogeny' / 'tree.nwk').write_text(text)

    tips = []

    def collect(node):
        if not node['children']:
            tips.append(node['name'])
        for c in node['children']:
            collect(c)

    collect(root)  # Newick order, so neighbouring tips are close relatives
    habitats = ['Soil'] * 6 + ['Sediment'] * 5 + ['Water'] * 5
    i, j = g.sample(range(16), 2)
    habitats[i], habitats[j] = habitats[j], habitats[i]  # habitat follows the tree, with exceptions
    rows = []
    for name, habitat in sorted(zip(tips, habitats)):
        size = {'Soil': 6.1, 'Sediment': 4.3, 'Water': 2.6}[habitat] + g.gauss(0, 0.45)
        rows.append([name, habitat, r(size, 2)])
    write_csv('phylogeny', 'traits.csv', ['tip', 'habitat', 'genome_size_mb'], rows)


# Network -------------------------------------------------------------------

def node_link():
    g = rng('node-link')
    nodes = [(f'N{i:02d}', f'Module {1 + (i - 1) // 12}') for i in range(1, 37)]
    edges = []
    for i in range(len(nodes)):
        for j in range(i + 1, len(nodes)):
            same = nodes[i][1] == nodes[j][1]
            if g.random() < (0.28 if same else 0.025):
                sign = 1 if (same or g.random() < 0.3) else -1
                edges.append([nodes[i][0], nodes[j][0], r(sign * g.uniform(0.45, 0.9), 2)])
    write_csv('node-link', 'nodes.csv', ['id', 'group'], nodes)
    write_csv('node-link', 'edges.csv', ['source', 'target', 'weight'], edges)


# Flow ----------------------------------------------------------------------

def sankey():
    g = rng('sankey')
    phyla = ['Pseudomonadota', 'Bacteroidota', 'Actinomycetota', 'Chloroflexota', 'Other']
    weights = {'Soil': [3, 1, 4, 2, 3], 'Sediment': [3, 2, 1, 4, 3], 'Water': [6, 4, 2, 1, 2]}
    counts = {}
    for habitat, n in [('Soil', 52), ('Sediment', 61), ('Water', 47)]:
        for _ in range(n):
            phylum = g.choices(phyla, weights[habitat])[0]
            quality = 'High quality' if g.random() < (0.35 if habitat == 'Sediment' else 0.5) else 'Medium quality'
            for key in [('Habitat', habitat, 'Phylum', phylum), ('Phylum', phylum, 'Quality', quality)]:
                counts[key] = counts.get(key, 0) + 1
    rows = [[a, b, c, d, v] for (a, b, c, d), v in sorted(counts.items(), key=lambda kv: (kv[0][0] != 'Habitat', kv[0]))]
    write_csv('sankey', 'data.csv', ['from_stage', 'from', 'to_stage', 'to', 'value'], rows)


# Time ----------------------------------------------------------------------

def time_series():
    g = rng('time-series')
    first = datetime.date(2026, 4, 1)
    storm_day = 62  # 2 June 2026
    rows = []
    for layer, base, amp, drop in [('Surface', 8.4, 0.6, 1.2), ('Mid-water', 7.1, 0.45, 1.2), ('Bottom', 5.6, 0.35, 2.2)]:
        for day in range(0, 150, 2):
            storm = -drop * math.exp(-(day - storm_day) / 12) if day >= storm_day else 0
            level = base + amp * math.sin(2 * math.pi * day / 58 + len(layer)) + storm + g.gauss(0, 0.12)
            rows.append([(first + datetime.timedelta(days=day)).isoformat(), layer, r(level, 2)])
    write_csv('time-series', 'data.csv', ['date', 'series', 'value'], rows)
    write_csv('time-series', 'events.csv', ['start', 'end', 'label'], [['2026-06-02', '2026-06-08', 'Storm']])


def survival():
    g = rng('survival')
    rows = []
    n = 0
    for group, scale in [('Control', 95), ('Infected', 34)]:
        for _ in range(60):
            n += 1
            t = g.weibullvariate(scale, 1.4)
            censor = g.uniform(20, 140)
            end = 60
            time, event = min(t, censor, end), int(t <= min(censor, end))
            rows.append([f'H{n:03d}', group, r(time, 1), event])
    write_csv('survival', 'data.csv', ['subject', 'group', 'time_days', 'event'], rows)


# Space ---------------------------------------------------------------------

def point_map():
    sites = {
        'Soil': [(-105.3, 40.1), (-60.5, -9.8), (-47.9, -15.8), (10.4, 51.2), (37.1, -1.2), (100.3, 30.6), (139.5, 36.2), (147.1, -33.4)],
        'Sediment': [(-72.6, 40.2), (-80.1, 25.4), (4.9, 54.1), (32.4, 31.6), (113.2, 18.1), (121.4, 24.3), (150.8, -35.2), (-175.2, 60.3)],
        'Water': [(-150.2, 20.4), (-30.1, 0.3), (-20.4, 45.1), (-45.3, -45.2), (70.2, -20.1), (160.4, 10.2), (0.2, -60.4), (-130.5, -30.2)],
    }
    g = rng('point-map')
    rows = []
    for habitat, points in sites.items():
        for i, (lon, lat) in enumerate(points, 1):
            rows.append([f'{habitat[:3].upper()}{i}', lon, lat, habitat, g.randint(3, 24)])
    write_csv('point-map', 'sites.csv', ['site', 'lon', 'lat', 'habitat', 'n_samples'], rows)
    source = ROOT / 'library' / 'point-map' / 'land.geojson'
    if not source.exists():
        raise SystemExit('library/point-map/land.geojson is missing; see library/point-map/README.md for its source.')


# Fields --------------------------------------------------------------------

def contour():
    rows = []
    for i in range(61):
        x = i * 5.0  # distance along the transect, km
        for j in range(41):
            depth = j * 10.0
            dome = 60 * math.exp(-((x - 170) / 55) ** 2)
            thermocline = 70 - dome + 10 * math.sin(x / 40)
            t = 9 + 17 / (1 + math.exp((depth - thermocline) / 18)) - depth * 0.006
            rows.append([x, depth, r(t, 2)])
    write_csv('contour', 'data.csv', ['distance_km', 'depth_m', 'temperature_c'], rows)


# Signals -------------------------------------------------------------------

def spectrum():
    g = rng('spectrum')
    peaks = [(620, 0.25, 9), (785, 0.45, 10), (1003, 1.0, 6), (1127, 0.35, 12), (1250, 0.4, 22), (1340, 0.55, 16), (1450, 0.75, 18), (1585, 0.3, 12), (1655, 0.85, 20)]
    rows = []
    for k, sample in enumerate(['Sample A', 'Sample B', 'Sample C']):
        for x in range(400, 1801, 2):
            y = 0.04 + 0.00006 * (x - 400)
            for centre, height, width in peaks:
                scale = height * (1 + 0.25 * k if centre in (785, 1585) else 1) * (1 - 0.2 * k if centre == 1655 else 1)
                y += scale / (1 + ((x - centre) / width) ** 2)
            rows.append([sample, x, r(y + g.gauss(0, 0.012), 4)])
    write_csv('spectrum', 'data.csv', ['sample', 'raman_shift_cm1', 'intensity'], rows)
    write_csv('spectrum', 'peaks.csv', ['position', 'label'], [[1003, '1003'], [1450, '1450'], [1655, '1655']])


# Images --------------------------------------------------------------------

def write_png(path, width, height, pixels):
    raw = b''.join(b'\x00' + bytes(row) for row in pixels)
    path.parent.mkdir(parents=True, exist_ok=True)

    def chunk(tag, data):
        return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)

    path.write_bytes(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0))
                     + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))


def image_channels():
    g = rng('image-channels')
    size = 192
    cells = []
    while len(cells) < 26:
        x, y, a = g.uniform(14, size - 14), g.uniform(14, size - 14), g.uniform(0, math.pi)
        if all((x - c[0]) ** 2 + (y - c[1]) ** 2 > 22 ** 2 for c in cells):
            foci = [(g.uniform(-0.7, 0.7), 0) for _ in range(g.choice([0, 0, 1, 2]))]
            cells.append((x, y, a, g.uniform(0.75, 1.0), foci))
    pixels = []
    for py in range(size):
        row = []
        for px in range(size):
            c1 = 6 + g.gauss(0, 2.5)
            c2 = 5 + g.gauss(0, 2.5)
            for x, y, a, bright, foci in cells:
                dx, dy = px - x, py - y
                u = dx * math.cos(a) + dy * math.sin(a)
                v = -dx * math.sin(a) + dy * math.cos(a)
                d = (u / 13) ** 2 + (v / 5) ** 2
                if d < 2.5:
                    c1 += 150 * bright * math.exp(-1.6 * d ** 3)
                    for fu, fv in foci:
                        c2 += 190 * math.exp(-(((u - fu * 13) / 2.3) ** 2 + ((v - fv) / 2.3) ** 2))
            row += [max(0, min(255, round(c1))), max(0, min(255, round(c2))), 0]
        pixels.append(row)
    write_png(LIBRARY / 'image-channels' / 'image.png', size, size, pixels)


# Sequences -----------------------------------------------------------------

def genome_tracks():
    g = rng('genome-tracks')
    categories = ['Transport', 'Metabolism', 'Regulation', 'Mobile element', 'Hypothetical']
    template = [(0.0, 1.1, 1, 'Regulation'), (1.3, 2.9, 1, 'Transport'), (3.0, 4.4, 1, 'Transport'), (4.7, 6.5, -1, 'Metabolism'),
                (6.6, 7.6, -1, 'Metabolism'), (7.9, 9.4, 1, 'Metabolism'), (9.6, 10.3, 1, 'Hypothetical'), (10.6, 12.2, -1, 'Regulation'),
                (12.5, 13.6, 1, 'Hypothetical'), (13.9, 15.2, 1, 'Transport')]
    genes, links = [], []
    previous = None
    for k, genome in enumerate(['Strain A', 'Strain B', 'Strain C']):
        shift = [0.0, 0.6, -0.3][k] + g.uniform(-0.08, 0.08)
        current = []
        for i, (s, e, strand, cat) in enumerate(template):
            if k == 1 and i == 6:  # an insertion in strain B
                current.append((s + shift, s + shift + 1.6, 1, 'Mobile element', f'mob{k}'))
                shift += 1.9
            if k == 2 and i == 3:  # a gene lost in strain C
                shift -= (e - s) + 0.3
                continue
            current.append((s + shift, e + shift, strand, cat, f'g{i + 1:02d}'))
        current = [(s + 0.5, e + 0.5, strand, cat, name) for s, e, strand, cat, name in current]  # loci start at 500 bp
        for s, e, strand, cat, name in current:
            genes.append([genome, r(s * 1000, 0), r(e * 1000, 0), strand, name, cat])
        if previous:
            for s1, e1, _, c1, n1 in previous[1]:
                for s2, e2, _, c2, n2 in current:
                    if n1 == n2:
                        links.append([previous[0], r(s1 * 1000, 0), r(e1 * 1000, 0), genome, r(s2 * 1000, 0), r(e2 * 1000, 0), r(g.uniform(72, 99), 1)])
        previous = (genome, current)
    write_csv('genome-tracks', 'genes.csv', ['genome', 'start', 'end', 'strand', 'gene', 'category'],
              [[a, int(b), int(c), d, e, f] for a, b, c, d, e, f in genes])
    write_csv('genome-tracks', 'links.csv', ['genome1', 'start1', 'end1', 'genome2', 'start2', 'end2', 'identity'],
              [[a, int(b), int(c), d, int(e), int(f), i] for a, b, c, d, e, f, i in links])
    assert set(row[5] for row in genes) <= set(categories)


# Multivariate --------------------------------------------------------------

def heatmap():
    g = rng('heatmap')
    samples = [(f'S{i:02d}', ['Soil', 'Sediment', 'Water'][(i - 1) // 4]) for i in range(1, 13)]
    rows = []
    for f in range(1, 21):
        favoured = ['Soil', 'Sediment', 'Water'][f % 3]
        base = g.lognormvariate(math.log(40), 0.9)
        row = [f'Feature {f:02d}']
        for _, habitat in samples:
            mean = base * (6 if habitat == favoured else 1) * (0.6 if f % 7 == 0 else 1)
            row.append(int(g.gammavariate(4, mean / 4)))
        rows.append(row)
    write_csv('heatmap', 'data.csv', ['feature'] + [s for s, _ in samples], rows)
    write_csv('heatmap', 'samples.csv', ['sample', 'habitat'], samples)


def ordination():
    g = rng('ordination')
    centres = {'Soil': [g.uniform(0.2, 2) for _ in range(25)], 'Sediment': [g.uniform(0.2, 2) for _ in range(25)], 'Water': [g.uniform(0.2, 2) for _ in range(25)]}
    rows = []
    n = 0
    for group, centre in centres.items():
        for _ in range(10):
            n += 1
            rows.append([f'S{n:02d}', group] + [int(g.gammavariate(3, 12 * c * g.uniform(0.6, 1.4) / 3)) for c in centre])
    write_csv('ordination', 'data.csv', ['sample', 'group'] + [f'F{i:02d}' for i in range(1, 26)], rows)


def upset():
    g = rng('upset')
    sets = ['Soil', 'Sediment', 'Water', 'Biofilm']
    p = {'Soil': 0.55, 'Sediment': 0.5, 'Water': 0.35, 'Biofilm': 0.3}
    rows = []
    for i in range(1, 321):
        shared = g.random() < 0.18
        member = [s for s in sets if g.random() < (0.85 if shared else p[s] * 0.6)]
        if not member:
            member = [g.choice(sets)]
        rows += [[f'ASV{i:03d}', s] for s in member]
    write_csv('upset', 'data.csv', ['item', 'set'], rows)


# Models --------------------------------------------------------------------

def roc_pr():
    g = rng('roc-pr')
    rows = []
    for i in range(1, 801):
        label = 1 if g.random() < 0.1 else 0
        a = 1 / (1 + math.exp(-(g.gauss(2.0 if label else -1.0, 1.0))))
        b = 1 / (1 + math.exp(-(g.gauss(1.2 if label else -0.9, 1.15))))
        rows.append([f'case_{i:03d}', label, r(a, 4), r(b, 4)])
    write_csv('roc-pr', 'data.csv', ['case', 'label', 'model_a', 'model_b'], rows)


# Diagrams ------------------------------------------------------------------

def workflow():
    nodes = [
        ['samples', 'Field samples', 1, 1, 'data'], ['metadata', 'Site metadata', 1, 3, 'data'],
        ['extract', 'DNA extraction', 2, 1, 'step'], ['chem', 'Water chemistry', 1, 2, 'data'],
        ['sequence', 'Sequencing', 3, 1, 'step'], ['qc', 'Read QC', 4, 1, 'step'],
        ['assembly', 'Assembly and binning', 5, 1, 'step'], ['legacy', 'Legacy amplicons', 4, 2, 'legacy'],
        ['annotation', 'Annotation', 6, 1, 'step'], ['models', 'Statistical models', 6, 3, 'step'],
        ['figures', 'Figures and tables', 7, 2, 'output'],
    ]
    edges = [['samples', 'extract'], ['extract', 'sequence'], ['sequence', 'qc'], ['qc', 'assembly'], ['assembly', 'annotation'],
             ['annotation', 'figures'], ['metadata', 'models'], ['chem', 'models'], ['annotation', 'models'], ['models', 'figures'],
             ['legacy', 'figures']]
    write_csv('workflow', 'nodes.csv', ['id', 'label', 'column', 'row', 'kind'], nodes)
    write_csv('workflow', 'edges.csv', ['from', 'to'], edges)


GENERATORS = [raincloud, histogram, ecdf, interval_plot, volcano, scatter_fit, correlation_matrix, stacked_bars, phylogeny,
              node_link, sankey, time_series, survival, point_map, contour, spectrum, image_channels, genome_tracks, heatmap,
              ordination, upset, roc_pr, workflow]

if __name__ == '__main__':
    for make in GENERATORS:
        make()
    print(f'Wrote example data for {len(GENERATORS)} formats in library/.')
