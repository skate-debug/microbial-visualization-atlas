import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {captionPrompts, captionText} from '../website/caption.js';
import {goals, planPair, planURL, planMarkdown} from '../website/planner.js';
import {filterEntries, filterReferences, filterFormats, SITE_URL} from '../website/catalogue-core.js';
import {specimenCSV, specimenData} from '../website/hero.js';

const read = async file => JSON.parse(await readFile(new URL('../data/' + file, import.meta.url)));
const {formats, structures} = await read('formats.json');
const {entries} = await read('catalogue.json');
const references = await read('references.json');
assert.deepEqual(Object.keys(goals).sort(), formats.map(f=>f.id).sort());
for (const s of structures) {
  const choices = formats.filter(f => f.structure === s.id);
  assert(choices.length > 0);
  assert.equal(new Set(choices.map(f => goals[f.id][0])).size, choices.length, s.name);
}
for (const f of formats) {
  const [a,b] = planPair(formats, f.id);
  assert.equal(a, f);
  assert(goals[f.id][0].trim());
  assert(b && a !== b && a.related.includes(b.id), f.id + ' needs a related alternative');
  for (const bad of [f.id, '__proto__', 'unknown']) assert.equal(planPair(formats, f.id, bad)[1], b);
  const text = planMarkdown([a,b]);
  for (const item of [a,b]) {
    assert(text.includes(item.question));
    assert(text.includes(item.pitfalls[0]));
    assert(text.includes('downloads/formats/' + item.id + '.zip'));
    item.caption.forEach(check => assert(text.includes('- [ ] ' + check)));
  }
  for (const other of formats) {
    if (f === other) continue;
    const url = new URL(planURL([a,other], SITE_URL + '?q=private&quick=saved#library'));
    assert.equal(url.hash, '#planner');
    assert.equal(url.pathname, new URL(SITE_URL).pathname);
    assert.deepEqual([...url.searchParams.keys()], ['plan','compare']);
    const pair = planPair(formats, url.searchParams.get('plan'), url.searchParams.get('compare'));
    assert(pair[0] === f && pair[1] === other);
  }
  const prompts = captionPrompts(f);
  assert.deepEqual(prompts.slice(1), f.caption);
  assert(captionText(f, []).includes('[' + f.caption[0] + ']'));
  assert(captionText(f, ['  Text. ', '  ']).startsWith('Text. ['));
  const complete = captionText(f, prompts.map((_,i) => 'Sentence ' + i));
  assert(!complete.includes('[') && complete.endsWith('.'));
  assert(captionText(f, ['What?', 'Line 2!']).startsWith('What? Line 2! '));
}
assert.deepEqual(planPair(formats,'__proto__','<script>').map(f=>f.id), ['ordination','heatmap']);

for (const r of references) {
  const query = {source:r.id};
  const recipes = filterEntries(entries, query, new Set(), references);
  const views = filterFormats(formats, query, new Set(), structures);
  assert.deepEqual(new Set([...recipes,...views]), new Set([...entries,...formats].filter(
    item => item.references.some(ref => ref.id === r.id)
  )));
  if (r.doi) assert(filterReferences(references, 'all', r.doi).includes(r));
}
for (const journal of ['Nature','Science','Cell']) {
  const items = filterEntries(entries,{journal},new Set(),references);
  assert(items.length);
  const ids = references.filter(r => r.journal === journal).map(r => r.id);
  assert.deepEqual(new Set(items),new Set(entries.filter(e => e.references.some(r => ids.includes(r.id)))));
  const direct = filterEntries(entries,{journal,quick:'direct'},new Set(),references);
  assert.deepEqual(direct,items.filter(e => e.evidence_status === 'direct'));
}
assert.equal(filterReferences(references,'R','Thompson nature 2017')[0].id,'R01');
assert.equal(filterReferences(references,'M','Thompson nature 2017').length,0);
assert.equal(filterReferences(references,'all','no-such-source-39782').length,0);
assert(filterFormats(formats,{q:'n_samples'}).some(f=>f.id==='point-map'));
const csv = specimenCSV().trim().split('\r\n');
assert.equal(csv.shift(),'isolate,habitat,cell_length_um');
assert.equal(new Set(csv.map(line=>line.split(',')[0])).size,80);
assert.deepEqual(csv.map(line=>line.split(',').slice(1)),specimenData().flatMap(
  g=>g.values.map(v=>[g.name,v.toFixed(2)])));
console.log(`Planner passed for ${formats.length * (formats.length-1)} pairs, ${formats.length} caption guides, ${references.length} sources and 80 CSV values.`);
