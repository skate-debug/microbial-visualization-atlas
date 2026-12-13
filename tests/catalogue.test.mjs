import assert from 'node:assert/strict';
import {readFile,access} from 'node:fs/promises';
import {filterEntries,filterFormats,usesField,STARTER_IDS,COLLECTIONS,loadSaved,persistSaved,recipeMarkdown,formatMarkdown,shortlistMarkdown,STORAGE_KEY,SITE_URL,REPO_URL} from '../website/catalogue-core.js';
import {previewSVG,previewType,setWorld} from '../website/previews.js';

const root=new URL('../',import.meta.url);
const read=async path=>JSON.parse(await readFile(new URL(path,root),'utf8'));
const {entries}=await read('data/catalogue.json');
const references=await read('data/references.json');
const {formats,structures,fields}=await read('data/formats.json');
const site=await read('data/site.json');
const {paths}=await read('website/assets/world-path.json');
setWorld(paths);

// Biology recipes -------------------------------------------------------------------
assert.equal(filterEntries(entries,{}).length,116);
assert.deepEqual(filterEntries(entries,{quick:'starter'}).map(e=>e.id),STARTER_IDS);
assert.equal(filterEntries(entries,{quick:'direct'}).length,43);
assert.equal(filterEntries(entries,{family:'VIR'}).length,6);
assert.equal(filterEntries(entries,{q:'this-does-not-exist-458'}).length,0);
assert(filterEntries(entries,{q:'viral hosts'}).some(e=>e.id==='VIR01'));
assert(filterEntries(entries,{q:'AMG'}).some(e=>e.id==='VIR04'));
assert(filterEntries(entries,{q:'heatmap'}).length>5);
assert(filterEntries(entries,{q:'raincloud'}).some(e=>e.id==='DIV03'),'recipes are found by the formats they use');
assert.equal(filterEntries(entries,{family:'VIR',quick:'direct'}).length,2);
for(const name of Object.keys(COLLECTIONS))assert.deepEqual(filterEntries(entries,{collection:name}).map(e=>e.id),COLLECTIONS[name].ids);
const sorted=filterEntries(entries,{sort:'az'}).map(e=>e.name);
assert.deepEqual(sorted,sorted.slice().sort((a,b)=>a.localeCompare(b)));

// General formats ---------------------------------------------------------------------
assert.equal(filterFormats(formats,{},new Set(),structures).length,formats.length);
assert.deepEqual(filterFormats(formats,{structure:'distribution'},new Set(),structures).map(f=>f.id),['histogram','box-points','violin','raincloud','ridgeline','ecdf','qq-plot']);
const mixed=filterFormats(formats,{},new Set(),structures);
assert.deepEqual(mixed.slice(0,structures.length).map(f=>f.structure),structures.map(s=>s.id),'library order opens with one format from each structure');
assert.deepEqual(mixed.filter(f=>f.structure==='distribution').map(f=>f.id),formats.filter(f=>f.structure==='distribution').map(f=>f.id),'library order keeps the order within a structure');
assert(filterFormats(formats,{field:'physics'},new Set(),structures).some(f=>f.id==='spectrum'));
assert(!filterFormats(formats,{field:'physics'},new Set(),structures).some(f=>f.id==='phylogeny'),'field filter excludes formats tagged for other fields');
assert(filterFormats(formats,{field:'physics'},new Set(),structures).some(f=>f.id==='raincloud'),'formats tagged "all" appear in every field');
assert(filterFormats(formats,{q:'spectroscopy'},new Set(),structures).some(f=>f.id==='spectrum'),'search covers alternative names');
assert(filterFormats(formats,{q:'PCoA'},new Set(),structures).some(f=>f.id==='ordination'));
assert(filterFormats(formats,{q:'how are the values spread'},new Set(),structures).some(f=>f.id==='histogram'),'search covers structure questions');
assert.equal(filterFormats(formats,{quick:'saved'},new Set(['ecdf']),structures).map(f=>f.id).join(),'ecdf');
const az=filterFormats(formats,{sort:'az'},new Set(),structures).map(f=>f.name);
assert.deepEqual(az,az.slice().sort((a,b)=>a.localeCompare(b)));
assert(usesField({fields:['all']},'earth')&&!usesField({fields:['biology']},'earth')&&usesField({fields:['biology']},''));

// Data integrity: formats, recipes, structures and files ------------------------------
const formatIds=new Set(formats.map(f=>f.id));
const structureIds=new Set(structures.map(s=>s.id));
const fieldIds=new Set(fields.map(f=>f.id));
const refIds=new Set(references.map(r=>r.id));
assert.equal(formatIds.size,formats.length,'format ids are unique');
for(const e of entries)for(const f of e.formats||[])assert(formatIds.has(f),`${e.id} links unknown format ${f}`);
for(const f of formats){
 assert(structureIds.has(f.structure),`${f.id}: unknown structure`);
 assert(f.fields.every(x=>x==='all'||fieldIds.has(x)),`${f.id}: unknown field`);
 assert(f.related.every(x=>formatIds.has(x)&&x!==f.id),`${f.id}: bad related format`);
 assert(f.references.every(r=>refIds.has(r.id)),`${f.id}: unknown reference`);
 for(const file of ['plot.py','plot.R','preview.svg','README.md',...f.files])await access(new URL(`library/${f.id}/${file}`,root));
}
assert.equal(SITE_URL,site.site_url,'catalogue-core SITE_URL matches data/site.json');
assert.equal(REPO_URL,site.repo_url,'catalogue-core REPO_URL matches data/site.json');

// Shortlist storage ------------------------------------------------------------------------
const saved=new Set(['PHY02','COM02']);
assert.equal(filterEntries(entries,{quick:'saved'},saved).length,2);
const valid=new Set([...entries.map(e=>e.id),...formats.map(f=>f.id)]);
const storage={data:new Map(),getItem(k){return this.data.get(k)},setItem(k,v){this.data.set(k,v)}};
assert(persistSaved(storage,new Set([...saved,'raincloud'])));
assert.deepEqual([...loadSaved(storage,valid)],[...saved,'raincloud']);
storage.setItem(STORAGE_KEY,'not JSON');assert.equal(loadSaved(storage,valid).size,0);
storage.setItem(STORAGE_KEY,'["PHY02","unknown",13,"ecdf"]');assert.deepEqual([...loadSaved(storage,valid)],['PHY02','ecdf']);
assert(!persistSaved({setItem(){throw new Error('denied')}},saved));

// Markdown exports -----------------------------------------------------------------------------
const phy02=entries.find(e=>e.id==='PHY02');
const markdown=recipeMarkdown(phy02,references,formats);
assert(markdown.includes('https://www.nature.com/articles/s41587-020-0718-6'));
assert(markdown.includes('Interpretation limit'));
assert(markdown.includes('## Built from formats')&&markdown.includes('?format=phylogeny'));
assert(!recipeMarkdown(entries.find(e=>!(e.formats||[]).length),references,formats).includes('Built from formats'));
const raincloud=formats.find(f=>f.id==='raincloud');
const fmt=formatMarkdown(raincloud,references,structures);
assert(fmt.includes(`${REPO_URL}/tree/main/library/raincloud`)&&fmt.includes('## Say in the caption')&&fmt.includes('Data structure: Distributions'));
assert(fmt.includes('Allen et al. (2019)'));
const both=shortlistMarkdown([phy02],references,[raincloud],formats,structures);
assert(both.startsWith('# My visualization shortlist')&&both.includes('# Formats')&&both.includes('# Biology recipes')&&both.includes('## Raincloud plot')&&both.includes('## Circular phylogeny'));

// Recipe previews stay deterministic -------------------------------------------------------------
for(const e of entries){
 assert(previewType(e.id),`Missing preview mapping for ${e.id}`);
 const svg=previewSVG(e.id,{label:e.name});
 assert(svg.startsWith('<svg'));
 assert(!/NaN|undefined|Infinity/.test(svg),`Non-finite SVG coordinate for ${e.id}`);
 assert.equal(svg,previewSVG(e.id,{label:e.name}),`Non-deterministic preview ${e.id}`);
}
console.log(`Library logic passed: ${entries.length} recipes, ${formats.length} formats with templates on disk, filters, shortlists, exports and deterministic previews.`);
