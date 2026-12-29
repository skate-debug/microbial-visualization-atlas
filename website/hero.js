// The hero specimen: one synthetic sample redrawn as five formats from the library.
// The value axis never moves, so each view re-encodes the same 80 observations.
// Points move with CSS transitions. The view advances when the active step's
// progress bar finishes its CSS animation, so the pause button, hovering the
// chart, an off-screen hero and the reduced-motion setting all stop it
// without timers.

import {t} from './i18n.js';

const SVG = 'http://www.w3.org/2000/svg';
export const WIDTH = 560, HEIGHT = 400;
const X0 = 74, X1 = 540, Y0 = 34, Y1 = 330;      // plot area, in viewBox units
const DOMAIN = [1.3, 5.3];                        // cell length, in micrometres
const BAND = (Y1 - Y0) / 2;                       // one row per habitat
const RADIUS = 4.2;                               // base point radius
const BIN = 0.14;                                 // histogram bin width, in micrometres
const GROUPS = [
  {id: 'soil', name: 'Soil', color: '#E69F00'},   // the atlas's fixed habitat colours
  {id: 'water', name: 'Water', color: '#0072B2'},
];
export const VIEWS = [
  {id: 'box', step: 'Box', format: 'box-points', name: 'Box plot with observations',
   text: 'The box spans the middle 50% of each group. Each dot represents one isolate.'},
  {id: 'histogram', step: 'Histogram', format: 'histogram', name: 'Histogram',
   text: 'At a bin width of 0.14 µm, the water samples form two clusters.'},
  {id: 'violin', step: 'Violin', format: 'violin', name: 'Violin plot',
   text: 'Width shows estimated density. Smoothing affects how clearly the two water peaks appear.'},
  {id: 'ecdf', step: 'ECDF', format: 'ecdf', name: 'Cumulative distribution',
   text: 'At any length, read the fraction of isolates at or below that value.'},
  {id: 'raincloud', step: 'Raincloud', format: 'raincloud', name: 'Raincloud plot',
   text: 'The density shows two clusters in water. The points show the gap between them.'},
];
const viewCopy = {
  box: ['specimen_box_step', 'specimen_box', 'specimen_box_text'],
  histogram: ['specimen_histogram', 'specimen_histogram', 'specimen_histogram_text'],
  violin: ['specimen_violin_step', 'specimen_violin', 'specimen_violin_text'],
  ecdf: ['specimen_ecdf_step', 'specimen_ecdf_name', 'specimen_ecdf_text'],
  raincloud: ['specimen_raincloud_step', 'specimen_raincloud', 'specimen_raincloud_text']
};
const groupName = g => t(g.id === 'soil' ? 'specimen_soil' : 'specimen_water');

// Data ---------------------------------------------------------------------------
function generator(seed) {   // mulberry32: small, fast and repeatable
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6D2B79F5) >>> 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
function gaussian(random) {
  const u = 1 - random(), v = random();
  return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v);
}
/** Cell lengths of 40 isolates per habitat: Soil is skewed, Water has two subpopulations. */
export function specimenData(seed = 20261210) {
  const random = generator(seed);
  const clip = v => Math.round(Math.min(5.2, Math.max(1.4, v)) * 100) / 100;
  const soil = Array.from({length: 40}, () => clip(Math.exp(Math.log(3) + 0.2 * gaussian(random))));
  const water = Array.from({length: 40}, (_, i) => clip(i < 20 ? 2.25 + 0.27 * gaussian(random) : 3.95 + 0.3 * gaussian(random)));
  return GROUPS.map((g, k) => ({...g, values: k ? water : soil, jitter: Array.from({length: 40}, () => random() * 2 - 1)}));
}

export function specimenCSV(data = specimenData()) {
  const rows = data.flatMap(g => g.values.map((value, i) =>
    [g.id + '-' + (i + 1), g.name, value.toFixed(2)].join(',')));
  return ['isolate,habitat,cell_length_um', ...rows, ''].join('\r\n');
}

// Statistics ---------------------------------------------------------------------
function quantile(sorted, p) {
  const i = (sorted.length - 1) * p, lo = Math.floor(i), hi = Math.ceil(i);
  return sorted[lo] + (sorted[hi] - sorted[lo]) * (i - lo);
}
export function summary(values) {
  const sorted = [...values].sort((a, b) => a - b);
  const q1 = quantile(sorted, 0.25), median = quantile(sorted, 0.5), q3 = quantile(sorted, 0.75), iqr = q3 - q1;
  const low = sorted.find(v => v >= q1 - 1.5 * iqr), high = sorted.findLast(v => v <= q3 + 1.5 * iqr);
  return {sorted, q1, median, q3, low, high};
}
function density(values) {   // Gaussian kernel, Silverman's bandwidth
  const {sorted, q1, q3} = summary(values), n = sorted.length;
  const mean = sorted.reduce((a, b) => a + b, 0) / n;
  const sd = Math.sqrt(sorted.reduce((a, v) => a + (v - mean) ** 2, 0) / (n - 1));
  const bw = 0.9 * Math.min(sd, (q3 - q1) / 1.34) * n ** -0.2;
  const from = Math.max(DOMAIN[0], sorted[0] - 2 * bw), to = Math.min(DOMAIN[1], sorted[n - 1] + 2 * bw);
  const grid = Array.from({length: 72}, (_, i) => from + ((to - from) * i) / 71);
  const dens = grid.map(g => sorted.reduce((a, v) => a + Math.exp(-0.5 * ((g - v) / bw) ** 2), 0));
  const peak = Math.max(...dens);
  return grid.map((g, i) => [g, dens[i] / peak]);
}

// Geometry -----------------------------------------------------------------------
const x = v => X0 + ((v - DOMAIN[0]) / (DOMAIN[1] - DOMAIN[0])) * (X1 - X0);
const centre = k => Y0 + BAND * (k + 0.5);
const floor = k => Y0 + BAND * (k + 1);
const cumulative = p => Y1 - p * (Y1 - Y0 - 14);
const STEP = ((X1 - X0) / (DOMAIN[1] - DOMAIN[0])) * BIN;   // one bin, in viewBox units
const round = v => Math.round(v * 10) / 10;

function binStacks(values) {   // histogram bin and stack height of each value, in data order
  const counts = new Map();
  return values.map(v => {
    const bin = Math.floor((v - DOMAIN[0]) / BIN + 1e-9), level = counts.get(bin) || 0;
    counts.set(bin, level + 1);
    return {bin, level};
  });
}

/** Where every point sits in a view: x, y, scale and opacity, in group order. */
export function layout(view, data) {
  return data.flatMap((g, k) => {
    const c = centre(k), stacks = binStacks(g.values), order = [...g.values.keys()].sort((a, b) => g.values[a] - g.values[b]);
    const rank = new Map(order.map((i, r) => [i, r]));
    return g.values.map((v, i) => {
      const j = g.jitter[i];
      switch (view) {
        case 'histogram': {
          const {bin, level} = stacks[i];
          return {x: x(DOMAIN[0] + (bin + 0.5) * BIN), y: floor(k) - 10 - (level + 0.5) * STEP, s: 1.5, o: 1};
        }
        case 'violin': return {x: x(v), y: c + j * 7, s: 0.55, o: 0.85};
        case 'ecdf': return {x: x(v), y: cumulative((rank.get(i) + 1) / g.values.length), s: 0.8, o: 1};
        case 'raincloud': return {x: x(v), y: c + 26 + j * 16, s: 0.7, o: 0.95};
        case 'start': return {x: x(v), y: floor(k) - 6, s: 0.2, o: 0};
        default: return {x: x(v), y: c + j * BAND * 0.3, s: 1, o: 0.95};   // box plot with observations
      }
    }).map(p => ({x: round(p.x), y: round(p.y), s: p.s, o: p.o}));
  });
}

function boxPath(stats, y, half) {
  const [a, b, m] = [x(stats.q1), x(stats.q3), x(stats.median)];
  return `M${round(x(stats.low))} ${y}H${round(a)}M${round(b)} ${y}H${round(x(stats.high))}`
    + `M${round(x(stats.low))} ${y - half / 2}v${half}M${round(x(stats.high))} ${y - half / 2}v${half}`
    + `M${round(a)} ${y - half}H${round(b)}V${y + half}H${round(a)}Z`
    + `M${round(m)} ${y - half}V${y + half}`;
}
function violinPath(curve, y, half, both) {
  const top = curve.map(([g, d]) => `${round(x(g))} ${round(y - d * half)}`);
  const bottom = curve.slice().reverse().map(([g, d]) => `${round(x(g))} ${round(both ? y + d * half : y)}`);
  return `M${top.join('L')}L${bottom.join('L')}Z`;
}
function ecdfPath(values) {
  const s = [...values].sort((a, b) => a - b), n = s.length;
  let d = `M${X0} ${cumulative(0)}`;
  s.forEach((v, i) => { d += `H${round(x(v))}V${round(cumulative((i + 1) / n))}`; });
  return `${d}H${X1}`;
}
function peaks(values) {   // the tallest histogram stack on each side of the gap between Water's two groups
  const tops = new Map();
  binStacks(values).forEach(({bin, level}) => tops.set(bin, Math.max(tops.get(bin) || 0, level + 1)));
  const split = Math.floor((3.1 - DOMAIN[0]) / BIN), sides = [[], []];
  for (const [bin, height] of tops) sides[bin < split ? 0 : 1].push([bin, height]);
  return sides.map(side => side.sort((a, b) => b[1] - a[1])[0]).filter(Boolean);
}

// Drawing ------------------------------------------------------------------------
function el(name, attributes = {}, children = []) {
  const node = document.createElementNS(SVG, name);
  for (const [key, value] of Object.entries(attributes)) node.setAttribute(key, value);
  node.append(...children);
  return node;
}
const text = (content, attributes) => el('text', attributes, [content]);

function drawFigure(data) {
  const svg = el('svg', {viewBox: `0 0 ${WIDTH} ${HEIGHT}`, role: 'img', 'aria-labelledby': 'specimen-svg-title specimen-svg-desc'});
  svg.append(el('title', {id: 'specimen-svg-title'}, [t('specimen_title')]),
    el('desc', {id: 'specimen-svg-desc'}, ['']));
  const stats = data.map(g => summary(g.values)), curves = data.map(g => density(g.values));
  const axis = el('g', {class: 'sp-axis'}, [el('path', {d: `M${X0} ${Y1 + 10}H${X1}`})]);
  for (let t = Math.ceil(DOMAIN[0]); t <= DOMAIN[1]; t++) axis.append(el('path', {d: `M${round(x(t))} ${Y1 + 10}v5`}), text(String(t), {x: round(x(t)), y: Y1 + 29, 'text-anchor': 'middle'}));
  axis.append(text(t('specimen_axis'), {x: (X0 + X1) / 2, y: Y1 + 55, 'text-anchor': 'middle', class: 'sp-title'}));

  const layer = (view, children) => el('g', {class: 'sp-layer', 'data-view': view}, children);
  const rows = el('g', {class: 'sp-layer sp-rows', 'data-views': 'box histogram violin raincloud'},
    data.map((g, k) => el('g', {}, [el('circle', {cx: 16, cy: centre(k) - 4, r: 3.5, fill: g.color}),
      text(groupName(g), {x: 25, y: centre(k), class: 'sp-label'})])));
  const boxes = layer('box', data.map((g, k) => el('path', {d: boxPath(stats[k], centre(k), 26), class: 'sp-box'})));
  const peak = peaks(data[1].values);
  const note = peak.length === 2 ? (() => {
    const [a, b] = peak.map(([bin, height]) => ({cx: x(DOMAIN[0] + (bin + 0.5) * BIN), top: floor(1) - 10 - height * STEP}));
    const y = Math.min(a.top, b.top) - 18, mid = (a.cx + b.cx) / 2;
    return [el('path', {d: `M${round(mid - 30)} ${round(y)}L${round(a.cx)} ${round(a.top - 5)}M${round(mid + 30)} ${round(y)}L${round(b.cx)} ${round(b.top - 5)}`, class: 'sp-note-line'}),
      text(t('specimen_peaks'), {x: round(mid), y: round(y - 4), 'text-anchor': 'middle', class: 'sp-note'})];
  })() : [];
  const histogram = layer('histogram', note);
  const violins = layer('violin', data.flatMap((g, k) => [
    el('path', {d: violinPath(curves[k], centre(k), 50, true), fill: g.color, stroke: g.color, class: 'sp-shape'}),
    el('path', {d: `M${round(x(stats[k].q1))} ${centre(k)}H${round(x(stats[k].q3))}`, class: 'sp-iqr'}),
    el('circle', {cx: round(x(stats[k].median)), cy: centre(k), r: 3.2, class: 'sp-median'})]));
  const ecdf = layer('ecdf', [
    el('path', {d: `M${X0 - 10} ${cumulative(0)}V${cumulative(1)}`, class: 'sp-yaxis'}),
    ...[0, 0.5, 1].flatMap(p => [el('path', {d: `M${X0 - 15} ${round(cumulative(p))}h5`, class: 'sp-yaxis'}),
      text(String(p), {x: X0 - 19, y: round(cumulative(p)) + 4, 'text-anchor': 'end'})]),
    text(t('specimen_ecdf'), {x: 0, y: 0, transform: `translate(16 ${(Y0 + Y1) / 2}) rotate(-90)`, 'text-anchor': 'middle', class: 'sp-title'}),
    ...data.map(g => el('path', {d: ecdfPath(g.values), stroke: g.color, pathLength: 1, class: 'sp-step'})),
    ...data.flatMap((g, k) => [el('circle', {cx: X0 + 12 + k * 70, cy: Y0 + 2, r: 3.5, fill: g.color}),
      text(groupName(g), {x: X0 + 20 + k * 70, y: Y0 + 6, class: 'sp-label'})])]);
  const clouds = layer('raincloud', data.flatMap((g, k) => [
    el('path', {d: violinPath(curves[k], centre(k) - 4, 58, false), fill: g.color, stroke: g.color, class: 'sp-shape'}),
    el('path', {d: boxPath(stats[k], centre(k) + 8, 5), class: 'sp-box sp-box-thin'})]));

  const points = el('g', {class: 'sp-points'});
  const circles = data.flatMap((g, k) => g.values.map((_, i) => {
    const c = el('circle', {r: RADIUS, fill: g.color, class: 'sp-point'});
    c.style.setProperty('--d', `${(i % 20) * 14 + k * 60}ms`);
    return c;
  }));
  points.append(...circles);
  svg.append(rows, boxes, histogram, violins, ecdf, clouds, points, axis);
  return {svg, circles, layers: [...svg.querySelectorAll('.sp-layer')], desc: svg.querySelector('desc')};
}

function place(circles, positions) {
  positions.forEach((p, i) => {
    circles[i].style.transform = `translate(${p.x}px, ${p.y}px) scale(${p.s})`;
    circles[i].style.opacity = p.o;
  });
}

const ICON = {
  pause: '<svg viewBox="0 0 12 12" aria-hidden="true"><path d="M2.5 2h2.4v8H2.5zM7.1 2h2.4v8H7.1z"/></svg>',
  play: '<svg viewBox="0 0 12 12" aria-hidden="true"><path d="M3 1.8 10.2 6 3 10.2Z"/></svg>',
};

/** Build the specimen inside `root`, replacing its fallback image. */
export function mountSpecimen(root, {reducedMotion = false} = {}) {
  const data = specimenData(), figure = drawFigure(data);
  const positions = Object.fromEntries([...VIEWS.map(v => v.id), 'start'].map(id => [id, layout(id, data)]));
  root.innerHTML = `<div class="specimen-top"><span class="specimen-kicker">${t('specimen_kicker')}</span>
    <button type="button" class="specimen-toggle"></button></div>
    <div class="specimen-plot"></div>
    <div class="specimen-steps" role="group" aria-label="${t('specimen_steps')}">${VIEWS.map((v, i) =>
      `<button type="button" data-step="${i}" aria-pressed="false"><span>${t(viewCopy[v.id][0])}</span><span class="step-bar" aria-hidden="true"><span></span></span></button>`).join('')}</div>
    <div class="specimen-caption"><p><strong></strong> <span></span></p><button type="button" class="text-button" data-open-format="">${t('specimen_explore')}</button></div>
    <p class="specimen-note">${t('specimen_note')} <button type="button" class="text-button" data-specimen-csv>${t('specimen_csv')}</button></p>`;
  root.querySelector('.specimen-plot').append(figure.svg);
  const steps = [...root.querySelectorAll('[data-step]')], toggle = root.querySelector('.specimen-toggle');
  const caption = root.querySelector('.specimen-caption'), open = caption.querySelector('[data-open-format]');
  let index = 0, playing = !reducedMotion;

  function setPlaying(on) {
    playing = on;
    root.classList.toggle('is-paused', !on);
    toggle.innerHTML = `${on ? ICON.pause : ICON.play}<span>${on ? t('specimen_pause') : t('specimen_play')}</span>`;
    toggle.setAttribute('aria-label', on ? t('specimen_pause_aria') : t('specimen_play_aria'));
  }
  function show(i) {
    index = (i + VIEWS.length) % VIEWS.length;
    const view = VIEWS[index];
    place(figure.circles, positions[view.id]);
    for (const layer of figure.layers) {
      const views = (layer.dataset.views || layer.dataset.view).split(' ');
      layer.classList.toggle('is-on', views.includes(view.id));
    }
    steps.forEach((b, j) => b.setAttribute('aria-pressed', String(j === index)));
    const copy = viewCopy[view.id];
    caption.querySelector('strong').textContent = `${t(copy[1])}.`;
    caption.querySelector('p span').textContent = t(copy[2]);
    open.dataset.openFormat = view.format;
    open.setAttribute('aria-label', `${t('specimen_explore')} — ${t(copy[1])}`);
    figure.desc.textContent = `${t(copy[1])}: ${t(copy[2])}`;
  }

  steps.forEach((b, i) => b.addEventListener('click', () => { if (playing) setPlaying(false); show(i); }));
  toggle.addEventListener('click', () => setPlaying(!playing));
  root.addEventListener('animationend', e => { if (e.animationName === 'specimen-progress' && playing) show(index + 1); });
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(([entry]) => root.classList.toggle('is-offscreen', !entry.isIntersecting)).observe(root);
  }

  root.classList.add('is-live');
  root.classList.toggle('is-auto', !reducedMotion);
  toggle.hidden = reducedMotion;
  setPlaying(playing);
  if (reducedMotion) { show(0); return; }
  root.classList.add('no-transition');                  // points start on their baselines, then rise into view
  place(figure.circles, positions.start);
  figure.svg.getBoundingClientRect();                   // commit the starting positions before animating
  root.classList.remove('no-transition');
  requestAnimationFrame(() => show(0));
}
