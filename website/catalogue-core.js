// Pure functions for the library explorer: filtering, saved shortlists and
// Markdown exports. No DOM access, so Node can test them directly.
export const STARTER_IDS=['PHY02','COM02','ORD01','DIV03','GEO01','NET03','GEN02','FUN04','COM03','EFF01','COM08','TIM01'];
export const COLLECTIONS={
 starter:{title:'Your first twelve views',description:'A focused starting set, from community patterns to genomic and ecological context.',ids:STARTER_IDS},
 communities:{title:'Community & place',description:'Eight complementary views of diversity, composition, geography and environmental gradients.',ids:['GEO01','DIV03','ORD01','COM02','COM03','ORD06','EFF05','EFF01']},
 genomes:{title:'Genomic stories',description:'Eight ways to connect evolutionary relationships, genomic organization and functional potential.',ids:['PHY02','PHY03','GEN02','GEN04','GEN06','GEN07','VIR04','QC02']},
 connections:{title:'Connected systems',description:'Eight views of ecological associations, metabolic processes, space and time.',ids:['NET01','VIR01','FUN04','FUN06','MUL01','TIM01','IMG02','COM08']}
};
export const CATEGORY_LABELS={GEO:'Study design & geography',DIV:'Diversity & distributions',COM:'Composition & membership',ORD:'Ordination & gradients',EFF:'Effects & associations',TIM:'Time & disturbance',PHY:'Phylogeny & evolution',GEN:'Comparative genomics',VIR:'Viromes & hosts',NET:'Ecological networks',FUN:'Function & biogeochemistry',MUL:'Multi-omics',IMG:'Spatial ecology & imaging',ML:'Prediction & models',ECO:'Ecological assembly',QC:'Quality & robustness'};
export const EVIDENCE={direct:'Verified example',adaptation:'Adapted from research',proposal:'Project possibility'};
export const STORAGE_KEY='microbial-atlas-shortlist-v1';
export const SITE_URL='https://skate-debug.github.io/microbial-visualization-atlas/';
export const REPO_URL='https://github.com/skate-debug/microbial-visualization-atlas';
export const prefixOf=id=>id.replace(/\d+$/,'');
const normalize=s=>String(s).normalize('NFKD').replace(/[̀-ͯ]/g,'').toLowerCase().replace(/[–—−-]/g,' ');
const synonyms={VIR:'virus viral virome viruses phage hosts',PHY:'phylogenetic phylogeny tree trees',TIM:'temporal time series succession longitudinal',GEO:'geography geographic spatial location map',DIV:'alpha diversity distribution distributions',COM:'community composition abundance membership',GEN:'gene genome genomic genomes metagenome',NET:'association interaction network networks',FUN:'functional function metabolism metabolic biogeochemical pathway pathways',MUL:'multiomics multi omics',IMG:'microscopy image imaging spatial cell cells',ML:'machine learning model prediction classifier',ECO:'ecology ecological assembly',QC:'quality control uncertainty robustness',ORD:'ordination beta diversity pcoa nmds',EFF:'effects differential abundance statistics'};
const words=q=>normalize(q||'').trim().split(/\s+/).filter(Boolean);

export function filterReferences(references, type='all', q=''){
 const terms=words(q);
 return references.filter(r=>{
  if(type!=='all'&&!r.id.startsWith(type))return false;
  const text=normalize([r.id,r.title,r.authors,r.journal,r.year,r.doi,r.figures,r.lesson].join(' '));
  return terms.every(term=>text.includes(term));
 });
}

// Biology recipes ---------------------------------------------------------------
export function filterEntries(entries,state={},saved=new Set(),references=[]){
 const terms=words(state.q);
 const journalRefs=state.journal?new Set(references.filter(r=>r.journal===state.journal).map(r=>r.id)):null;
 const collection=Object.hasOwn(COLLECTIONS,state.collection)?COLLECTIONS[state.collection]:undefined;
 let filtered=entries.filter(e=>{
  const prefix=prefixOf(e.id);
  if(state.family&&prefix!==state.family)return false;
  if(state.source&&!e.references.some(ref=>ref.id===state.source))return false;
  if(journalRefs&&!e.references.some(ref=>journalRefs.has(ref.id)))return false;
  if(state.quick==='starter'&&!STARTER_IDS.includes(e.id))return false;
  if(state.quick==='direct'&&e.evidence_status!=='direct')return false;
  if(state.quick==='saved'&&!saved.has(e.id))return false;
  if(collection&&!collection.ids.includes(e.id))return false;
  const haystack=normalize([e.id,e.name,e.family,e.question,e.minimum_data,e.design_tip,e.interpretation_limit,e.search||'',synonyms[prefix]||'',(e.formats||[]).join(' ')].join(' '));
  return terms.every(w=>haystack.includes(w));
 });
 const curated=collection?.ids||STARTER_IDS;
 return filtered.slice().sort((a,b)=>{
  if(state.sort==='az')return a.name.localeCompare(b.name);
  if(state.sort==='id')return a.id.localeCompare(b.id);
  const ai=curated.indexOf(a.id),bi=curated.indexOf(b.id);
  return (ai<0?1000:ai)-(bi<0?1000:bi)||entries.indexOf(a)-entries.indexOf(b);
 });
}

// General formats ------------------------------------------------------------------
export const usesField=(format,field)=>!field||format.fields.includes('all')||format.fields.includes(field);
export function filterFormats(formats,state={},saved=new Set(),structures=[]){
 const terms=words(state.q);
 const structureName=Object.fromEntries(structures.map(s=>[s.id,`${s.name} ${s.question}`]));
 const filtered=formats.filter(f=>{
  if(state.structure&&f.structure!==state.structure)return false;
  if(state.source&&!f.references.some(ref=>ref.id===state.source))return false;
  if(!usesField(f,state.field))return false;
  if(state.quick==='saved'&&!saved.has(f.id))return false;
  const inputs=f.data?.columns.map(c=>c.name+' '+c.meaning).join(' ');
  const haystack=normalize([f.id,f.name,(f.aka||[]).join(' '),structureName[f.structure]||f.structure,f.question,f.summary,f.use_when,f.avoid_when,f.data?.unit,inputs,(f.pitfalls||[]).join(' '),f.search||''].join(' '));
  return terms.every(w=>haystack.includes(w));
 });
 if(state.sort==='az')return filtered.slice().sort((a,b)=>a.name.localeCompare(b.name));
 if(state.structure)return filtered;  // within one structure, the library's own order
 // Across structures, take one format from each structure in turn, so the first screen shows the range.
 const rank=new Map(structures.map((s,i)=>[s.id,i])),seen=new Map();
 return filtered.map(f=>{const round=seen.get(f.structure)||0;seen.set(f.structure,round+1);return{f,round};})
  .sort((a,b)=>a.round-b.round||(rank.get(a.f.structure)??rank.size)-(rank.get(b.f.structure)??rank.size))
  .map(x=>x.f);
}

// Shortlist ------------------------------------------------------------------------
export function loadSaved(storage,validIds){
 try{const ids=JSON.parse(storage?.getItem(STORAGE_KEY)||'[]');return new Set(Array.isArray(ids)?ids.filter(id=>typeof id==='string'&&validIds.has(id)):[]);}catch{return new Set();}
}
export function persistSaved(storage,saved){try{if(!storage)return false;storage.setItem(STORAGE_KEY,JSON.stringify([...saved]));return true;}catch{return false;}}

// Markdown exports -------------------------------------------------------------------
function sourceLines(items,references){
 const refs=new Map(references.map(r=>[r.id,r]));
 return items.map(x=>{const r=refs.get(x.id);return r?`- [${r.authors} (${r.year}), ${r.journal}](${r.url}) — ${x.locator}`:'';}).filter(Boolean);
}
export function recipeMarkdown(entry,references,formats=[]){
 const sources=sourceLines(entry.references,references);
 const built=(entry.formats||[]).map(id=>formats.find(f=>f.id===id)).filter(Boolean)
  .map(f=>`- [${f.name}](${SITE_URL}?format=${f.id}#library), templates: ${REPO_URL}/tree/main/library/${f.id}`);
 return `# ${entry.name}\n\nCatalogue ID: ${entry.id}\nFamily: ${entry.family}\nEvidence: ${EVIDENCE[entry.evidence_status]}\n\n## Scientific question\n\n${entry.question}\n\n## Minimum data\n\n${entry.minimum_data}.\n\n## Design guidance\n\n${entry.design_tip}.\n\n## Interpretation limit\n\n${entry.interpretation_limit}.\n\n${built.length?`## Built from formats\n\n${built.join('\n')}\n\n`:''}## References\n\n${sources.length?sources.join('\n'):'Additional project proposal; no inspected journal example is claimed.'}\n\n---\n\nFrom the [Research Visualization Atlas](${SITE_URL}?recipe=${entry.id}). Website previews are synthetic illustrations, not study data.\n`;
}
export function formatMarkdown(format,references,structures=[]){
 const structure=structures.find(s=>s.id===format.structure);
 const sources=sourceLines(format.references,references);
 const columns=format.data.columns.map(c=>`| \`${c.name}\` | ${c.type} | ${c.meaning} |`).join('\n');
 return `# ${format.name}\n\nFormat: ${format.id}${structure?`\nData structure: ${structure.name}`:''}\nTemplates: ${REPO_URL}/tree/main/library/${format.id} (Python: plot.py, R: plot.R)\n\n## Question it answers\n\n${format.question}\n\n${format.summary}\n\n## Use it when\n\n${format.use_when}\n\n## Avoid it when\n\n${format.avoid_when}\n\n## Data\n\n${format.data.unit}.\n\n| Column or file | Type | Meaning |\n| --- | --- | --- |\n${columns}\n\n## Read it carefully\n\n${format.pitfalls.map(p=>`- ${p}`).join('\n')}\n\n## Say in the caption\n\n${format.caption.map(c=>`- ${c}`).join('\n')}\n${sources.length?`\n## Sources\n\n${sources.join('\n')}\n`:''}\n---\n\nFrom the [Research Visualization Atlas](${SITE_URL}?format=${format.id}#library). Example data in the templates are synthetic.\n`;
}
export function shortlistMarkdown(entries,references,formats=[],allFormats=formats,structures=[]){
 const parts=[];
 if(formats.length)parts.push('# Formats\n\n'+formats.map(f=>formatMarkdown(f,references,structures).replace(/^# /,'## ')).join('\n\n'));
 if(entries.length)parts.push((formats.length?'# Biology recipes\n\n':'')+entries.map(e=>recipeMarkdown(e,references,allFormats).replace(/^# /,'## ')).join('\n\n'));
 return '# My visualization shortlist\n\n'+parts.join('\n\n');
}
