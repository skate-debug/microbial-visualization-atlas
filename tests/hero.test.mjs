import assert from 'node:assert/strict';
import {VIEWS, WIDTH, HEIGHT, specimenData, layout, summary} from '../website/hero.js';

// The specimen data are fixed: the same seed gives the same values.
const data = specimenData();
assert.deepEqual(specimenData(), data, 'the specimen is repeatable');
assert.deepEqual(data.map(g => g.name), ['Soil', 'Water']);
assert.deepEqual(data.map(g => g.color), ['#E69F00', '#0072B2'], 'habitats keep the atlas colours');
for (const g of data) {
  assert.equal(g.values.length, 40);
  assert(g.values.every(v => v >= 1.4 && v <= 5.2), `${g.name}: values stay inside the axis`);
}

// Water is bimodal: few values fall in the gap between its two groups.
const water = data[1].values;
assert(water.filter(v => v > 2.9 && v < 3.3).length < 4, 'Water keeps a gap between its two peaks');
const soil = summary(data[0].values);
assert(soil.q1 < soil.median && soil.median < soil.q3 && soil.low <= soil.q1 && soil.high >= soil.q3);

// Every view places all 80 points inside the figure, and each links to a real format.
const ids = new Set(VIEWS.map(v => v.id));
assert.equal(ids.size, VIEWS.length);
for (const view of [...ids, 'start']) {
  const points = layout(view, data);
  assert.equal(points.length, 80, `${view}: one position per observation`);
  for (const p of points) {
    assert(Number.isFinite(p.x) && Number.isFinite(p.y), `${view}: finite position`);
    assert(p.x >= 0 && p.x <= WIDTH && p.y >= 0 && p.y <= HEIGHT, `${view}: point inside the figure`);
  }
}
const histogram = layout('histogram', data);
const keys = histogram.map(p => `${p.x},${p.y}`);
assert.equal(new Set(keys).size, keys.length, 'histogram dots never sit on top of each other');
const formatIds = new Set(JSON.parse(await (await import('node:fs/promises')).readFile(new URL('../data/formats.json', import.meta.url), 'utf8')).formats.map(f => f.id));
for (const v of VIEWS) assert(formatIds.has(v.format), `${v.id}: links to format ${v.format}`);

console.log(`Hero specimen passed: ${VIEWS.length} views of 80 observations.`);
