import {previewSVG,setWorld,escapeText as esc} from './previews.js';
import {COLLECTIONS,CATEGORY_LABELS,EVIDENCE,REPO_URL,prefixOf,filterEntries,filterReferences,filterFormats,loadSaved,persistSaved,recipeMarkdown,formatMarkdown,shortlistMarkdown} from './catalogue-core.js';
import {mountCaption} from './caption.js';
import {mountPlanner} from './planner.js';
import {mountSpecimen,specimenCSV} from './hero.js';
import {reducedMotion,initHeader,initScrollSpy,initReveal,initCounters,snapshot,playFlip,pulse} from './motion.js';

const $=s=>document.querySelector(s);
const $$=s=>[...document.querySelectorAll(s)];
const bookmark='<svg viewBox="0 0 16 19" fill="none" stroke="currentColor" stroke-width="1.2" aria-hidden="true"><path d="M3 2.5h10v14l-5-3-5 3z"/></svg>';
const QUICK={formats:[['all','All formats'],['saved','Shortlist']],recipes:[['all','All recipes'],['starter','Start here'],['direct','Verified examples'],['saved','Shortlist']]};
const SORTS={formats:[['library','Library order'],['az','Name A–Z']],recipes:[['curated','Curated order'],['az','Name A–Z'],['id','Catalogue ID']]};
let entries=[],formats=[],structures=[],fields=[],references=[],saved=new Set(),storage=null,visibleCount=12,current=null,referenceFilter='all',allReferences=false,toastTimer,searchTimer;
const defaultState=(view='formats')=>({view,q:'',structure:'',field:'',family:'',journal:'',source:'',quick:'all',collection:'',sort:view==='formats'?'library':'curated'});
let state=defaultState(),planner,journals=[];
const dialog=$('#recipe-dialog');
const codeCache=new Map();
try{storage=window.localStorage;}catch{/* Shortlisting still works in memory. */}

const version=new URL(import.meta.url).search;
async function readJSON(url){const response=await fetch(url+version);if(!response.ok)throw new Error(`Could not load ${url} (${response.status})`);return response.json();}
function toast(message){$('#toast').textContent=message;$('#toast').classList.add('show');clearTimeout(toastTimer);toastTimer=setTimeout(()=>$('#toast').classList.remove('show'),2800);}
function safeURL(value){try{const u=new URL(value);return ['https:','http:'].includes(u.protocol)?esc(u.href):'#';}catch{return '#';}}
const structureOf=id=>structures.find(s=>s.id===id);
const fieldText=f=>f.fields.includes('all')?'All fields':f.fields.map(id=>fields.find(x=>x.id===id)?.name||id).join(', ');
const fieldShort=f=>{if(f.fields.includes('all'))return 'All fields';const names=f.fields.map(id=>fields.find(x=>x.id===id)?.name||id);return names.length>2?`${names.slice(0,2).join(', ')} +${names.length-2}`:names.join(', ');};
const folder=f=>`./library/${encodeURIComponent(f.id)}/`;
function statusHTML(e){return `<span class="status-dot ${esc(e.evidence_status)}"></span>${esc(EVIDENCE[e.evidence_status])}`;}
function saveButton(id,name){const on=saved.has(id);return `<button type="button" class="save-recipe ${on?'is-saved':''}" data-save="${esc(id)}" aria-label="${on?'Remove':'Save'} ${esc(name)} ${on?'from':'to'} shortlist" aria-pressed="${on}">${bookmark}</button>`;}

function recipeCardHTML(e,index){
 const family=CATEGORY_LABELS[prefixOf(e.id)]||e.family;
 return `<article class="gallery-card" data-recipe-id="${e.id}">${saveButton(e.id,e.name)}<button type="button" class="preview-open" data-open="${e.id}" aria-label="Explore ${esc(e.name)}"><div class="card-preview theme-${index%5}"><span class="preview-id">${e.id}</span>${previewSVG(e.id,{decorative:true})}</div></button><div class="card-copy"><div class="card-eyebrow">${statusHTML(e)}</div><h3><button type="button" class="card-title" data-open="${e.id}">${esc(e.name)}</button></h3><p class="card-question">${esc(e.question)}</p><div class="card-footer"><span>${esc(family)}</span><span>${e.priority==='starter'?'STARTER':'SPECIALIST'}</span></div></div></article>`;
}
function formatCardHTML(f,index){
 const s=structureOf(f.structure),[w,h]=f.size_mm;
 return `<article class="gallery-card format-card" data-format-id="${esc(f.id)}">${saveButton(f.id,f.name)}<button type="button" class="preview-open" data-open-format="${esc(f.id)}" aria-label="Explore ${esc(f.name)}"><div class="card-preview format-preview theme-${index%5}"><img src="${folder(f)}preview.svg" alt="" width="${w*4}" height="${h*4}" loading="lazy" decoding="async"></div></button><div class="card-copy"><div class="card-eyebrow"><span class="status-dot tested"></span>${esc(s?.name||f.structure)}</div><h3><button type="button" class="card-title" data-open-format="${esc(f.id)}">${esc(f.name)}</button></h3><p class="card-question">${esc(f.question)}</p><div class="card-footer"><span title="${esc(fieldText(f))}">${esc(fieldShort(f))}</span><span>PYTHON · R</span></div></div></article>`;
}

function updateURL({push=false,anchor}={}){
 const url=new URL(window.location.href);
 for(const key of [...url.searchParams.keys()])if(!['plan','compare'].includes(key))url.searchParams.delete(key);
 if(state.view==='recipes'||state.source||current?.type==='recipe')url.searchParams.set('library',state.view);
 for(const key of ['q','structure','field','family','journal','source','collection'])if(state[key])url.searchParams.set(key,state[key]);
 if(state.quick!=='all')url.searchParams.set('quick',state.quick);
 if(state.sort!==defaultState(state.view).sort)url.searchParams.set('sort',state.sort);
 if(current)url.searchParams.set(current.type,current.id);
 if(anchor)url.hash=anchor;
 else if(current&&url.hash!=='#planner')url.hash='library';
 window.history[push?'pushState':'replaceState']({},'',url);
}
function readLocation(){
 const p=new URLSearchParams(window.location.search);
 const legacyQuick=['starter','direct','saved'].includes(p.get('view'))?p.get('view'):null;   // links from Edition 01
 const view=p.get('library')==='formats'?'formats':p.get('library')==='recipes'||legacyQuick||(p.get('recipe')&&!p.get('format'))||p.get('family')||p.get('collection')||p.get('journal')||p.get('source')?'recipes':'formats';
 const next=defaultState(view);
 next.q=(p.get('q')||'').slice(0,500);
 if(view==='formats'){
  if(structures.some(s=>s.id===p.get('structure')))next.structure=p.get('structure');
  if(fields.some(f=>f.id===p.get('field')))next.field=p.get('field');
 }else{
  if(journals.includes(p.get('journal')))next.journal=p.get('journal');
  if(Object.hasOwn(CATEGORY_LABELS,p.get('family')))next.family=p.get('family');
  if(Object.hasOwn(COLLECTIONS,p.get('collection')))next.collection=p.get('collection');
 }
 const items=view==='formats'?formats:entries;
 if(p.has('source')&&items.some(item=>item.references.some(r=>r.id===p.get('source'))))next.source=p.get('source');
 const quick=p.get('quick')||legacyQuick;
 if(QUICK[view].some(([id])=>id===quick))next.quick=quick;
 if(SORTS[view].some(([id])=>id===p.get('sort')))next.sort=p.get('sort');
 state=next;
 if(p.get('format'))return {type:'format',id:p.get('format')};
 if(p.get('recipe'))return {type:'recipe',id:p.get('recipe')};
 return null;
}

function renderControls(){
 const formatsView=state.view==='formats';
 $$('button[data-view]').forEach(b=>{const on=b.dataset.view===state.view;b.classList.toggle('is-active',on);b.setAttribute('aria-pressed',String(on));});
 $('#quick-filters').innerHTML=QUICK[state.view].map(([id,label])=>`<button type="button" data-quick="${id}" class="${state.quick===id?'is-active':''}" aria-pressed="${state.quick===id}">${label}${id==='saved'?` <span id="saved-count">${saved.size}</span>`:''}</button>`).join('');
 $('#sort').innerHTML=SORTS[state.view].map(([id,label])=>`<option value="${id}">${label}</option>`).join('');
 $('#sort').value=state.sort;
 $('#field-wrap').hidden=!formatsView;
 $('#field').value=state.field;
 $('#journal-wrap').hidden=formatsView;
 $('#journal').value=state.journal;
 $('#category-heading').textContent=formatsView?'Data structures':'Research themes';
 const link=$('#data-download');
 link.href=formatsView?'./data/formats.json':'./data/catalogue.json';
 link.setAttribute('download',formatsView?'research-visualization-formats.json':'research-visualization-recipes.json');
 link.firstChild.textContent=formatsView?'Download all formats ':'Download all recipes ';
 $('#data-download-note').textContent=formatsView?`JSON · ${formats.length} formats`:`JSON · ${entries.length} recipes`;
 $('#search').placeholder=formatsView?'Try ‘distribution’, ‘spectra’, or ‘phylogeny’…':'Try ‘heatmap’, ‘viral hosts’, or ‘time series’…';
 $('#gallery-note').textContent=formatsView?'Format previews are drawn by each Python template from synthetic example data.':'Original illustrative previews with synthetic values. Open a recipe for data requirements, references and the formats it is built from.';
}
function renderCategories(){
 const button=(id,name,count,active)=>`<button class="category-button ${active?'is-active':''}" type="button" data-category="${esc(id)}" aria-pressed="${active}"><span>${esc(name)}</span><span>${count}</span></button>`;
 if(state.view==='formats'){
  const available=filterFormats(formats,{...state,structure:''},saved,structures),counts=new Map();
  for(const f of available)counts.set(f.structure,(counts.get(f.structure)||0)+1);
  $('#category-list').innerHTML=button('','All data structures',available.length,!state.structure)+structures.map(s=>button(s.id,s.name,counts.get(s.id)||0,state.structure===s.id)).join('');
 }else{
  const available=filterEntries(entries,{...state,family:''},saved,references),counts=new Map();
  for(const e of available){const p=prefixOf(e.id);counts.set(p,(counts.get(p)||0)+1);}
  $('#category-list').innerHTML=button('','All research themes',available.length,!state.family)+Object.entries(CATEGORY_LABELS).map(([id,name])=>button(id,name,counts.get(id)||0,state.family===id)).join('');
 }
}
const cardKey=el=>el.dataset.formatId?`format:${el.dataset.formatId}`:el.dataset.recipeId?`recipe:${el.dataset.recipeId}`:'';
function renderGallery({animate=false}={}){
 const gallery=$('#gallery'),before=animate?snapshot(gallery,cardKey):null;
 renderControls();
 const formatsView=state.view==='formats';
 const filtered=formatsView?filterFormats(formats,state,saved,structures):filterEntries(entries,state,saved,references);
 const shown=filtered.slice(0,visibleCount);
 gallery.innerHTML=shown.map(formatsView?formatCardHTML:recipeCardHTML).join('');
 const noun=formatsView?'formats':'recipes';
 const scope=formatsView?[structureOf(state.structure)?.name,fields.find(f=>f.id===state.field)?.name].filter(Boolean).join(' · '):[CATEGORY_LABELS[state.family],state.journal].filter(Boolean).join(' · ');
 $('#results-label').textContent=filtered.length?`Showing ${shown.length} of ${filtered.length} ${noun}${scope?' · '+scope:''}`:`0 ${noun} found`;
 $('#load-more').hidden=shown.length>=filtered.length;
 $('#load-more').textContent=`Show ${Math.min(12,filtered.length-shown.length)} more ${noun}`;
 $('#empty-state').hidden=!!filtered.length;
 $('#empty-message').textContent=state.quick==='saved'&&!saved.size?'Save formats or recipes with the bookmark on any card. Your shortlist stays in this browser.':'Try a broader search, another category, or reset your filters.';
 const active=state.q||state.structure||state.field||state.family||state.journal||state.source||state.quick!=='all'||state.collection||state.sort!==defaultState(state.view).sort;
 $('#reset-filters').hidden=!active;
 const source=references.find(r=>r.id===state.source);
 $('#active-collection').hidden=!state.collection&&!source;
 if(source)$('#active-collection').textContent=`${formatsView?'Formats':'Recipes'} citing ${source.authors} (${source.year}) · ${source.title}`;
 if(state.collection)$('#active-collection').textContent=`${COLLECTIONS[state.collection].title} — ${COLLECTIONS[state.collection].description}`;
 $('#search').value=state.q;
 updateSavedControls();renderCategories();
 playFlip(gallery,before,cardKey);
}
function updateSavedControls(){
 const local=(state.view==='formats'?formats:entries).filter(x=>saved.has(x.id)).length;
 if($('#saved-count'))$('#saved-count').textContent=local;
 if(state.quick==='saved'&&saved.size&&!local)$('#empty-message').textContent=`Switch to ${state.view==='formats'?'Biology recipes':'Formats'} to see your saved items.`;
 $('#export-shortlist').textContent=saved.size?`Export shortlist (${saved.size})`:'Export shortlist';
 $('#export-shortlist').disabled=!saved.size;
 $$('[data-save]').forEach(b=>{const id=b.dataset.save,item=entries.find(e=>e.id===id)||formats.find(f=>f.id===id),on=saved.has(id);if(!item)return;b.classList.toggle('is-saved',on);b.setAttribute('aria-pressed',String(on));if(b.classList.contains('save-recipe'))b.setAttribute('aria-label',`${on?'Remove':'Save'} ${item.name} ${on?'from':'to'} shortlist`);else b.innerHTML=`${on?'Saved to shortlist':'Save to shortlist'} <span aria-hidden="true">${on?'✓':'+'}</span>`;});
}
function toggleSaved(id){
 if(!entries.some(e=>e.id===id)&&!formats.some(f=>f.id===id))return;
 const wasSaved=saved.has(id);wasSaved?saved.delete(id):saved.add(id);
 const persisted=persistSaved(storage,saved);
 if(state.quick==='saved')renderGallery({animate:true});else updateSavedControls();
 $$(`[data-save="${CSS.escape(id)}"]`).forEach(pulse);
 toast(wasSaved?'Removed from your shortlist.':persisted?'Saved to your shortlist.':'Saved for this tab. Browser storage is unavailable.');
}
function changeState(patch,{push=true,scroll=false}={}){
 clearTimeout(searchTimer);state={...state,...patch};visibleCount=12;updateURL({push,anchor:'library'});renderGallery({animate:true});
 if(scroll)$('#library').scrollIntoView({behavior:reducedMotion()?'auto':'smooth'});
}
function switchView(view,extra={}){changeState({...defaultState(view),q:state.q,quick:state.quick==='saved'?'saved':'all',...extra});}
function resetFilters(){changeState(defaultState(state.view));}
function referenceLink(ref){const r=references.find(r=>r.id===ref.id);if(!r)return'';return `<li><a href="${safeURL(r.url)}" target="_blank" rel="noopener noreferrer">${esc(r.authors)} (${r.year}) · ${esc(r.journal)}</a><small>${esc(ref.locator)}</small></li>`;}

function showDialog(){
 if(!dialog.open){dialog.append($('#toast'));dialog.showModal();document.body.classList.add('dialog-open');}
 else if(!reducedMotion())$('#recipe-content').animate?.([{opacity:0,transform:'translateY(8px)'},{opacity:1,transform:'none'}],{duration:260,easing:'ease-out'});
 dialog.scrollTop=0;$('#close-dialog').focus({preventScroll:true});
}
function openRecipe(id,{history=true}={}){
 const e=entries.find(e=>e.id===id);if(!e){toast('That recipe could not be found.');return;}
 current={type:'recipe',id};
 const built=(e.formats||[]).map(fid=>formats.find(f=>f.id===fid)).filter(Boolean);
 $('#recipe-content').innerHTML=`<article class="recipe-detail"><div class="detail-visual"><div class="eyebrow">RECIPE ${e.id} / ${esc(CATEGORY_LABELS[prefixOf(id)])}</div>${previewSVG(id,{label:'Synthetic illustration of '+e.name})}<blockquote>${esc(e.question)}</blockquote><div class="detail-family">${esc(e.family)}</div><p class="preview-disclaimer">Illustration with synthetic values. See the linked paper for the original data and findings.</p></div><div class="detail-info"><div class="card-eyebrow">${statusHTML(e)}</div><h2 id="detail-title">${esc(e.name)}</h2><h3>What you need</h3><p>${esc(e.minimum_data)}.</p><h3>Make it clear</h3><p>${esc(e.design_tip)}.</p><div class="detail-limit"><h3>Read it carefully</h3><p>${esc(e.interpretation_limit)}.</p></div>${built.length?`<h3>Built from formats</h3><div class="chip-list">${built.map(f=>`<button type="button" class="chip" data-open-format="${esc(f.id)}">${esc(f.name)}</button>`).join('')}</div><p class="template-note">Each format has a runnable Python and R template to start from.</p>`:''}<h3>Follow the evidence</h3>${e.references.length?`<ul class="detail-references">${e.references.map(referenceLink).join('')}</ul>`:'<p>This is an additional project proposal. No inspected journal example is claimed.</p>'}<div class="detail-actions"><button type="button" class="button button-primary" data-save="${e.id}" aria-pressed="${saved.has(id)}">Save to shortlist +</button><button type="button" class="button button-outline" data-download="${e.id}">Recipe .md</button><button type="button" class="text-button" id="copy-recipe-link">Copy link</button></div></div></article>`;
 updateSavedControls();if(history)updateURL({push:true});
 showDialog();
}
function openFormat(id,{history=true}={}){
 const f=formats.find(f=>f.id===id);if(!f){toast('That format could not be found.');return;}
 current={type:'format',id};
 const s=structureOf(f.structure),base=folder(f),[w,h]=f.size_mm;
 const used=entries.filter(e=>(e.formats||[]).includes(f.id));
 const related=f.related.map(r=>formats.find(x=>x.id===r)).filter(Boolean);
 const files=['plot.py','plot.R',...f.files];
 $('#recipe-content').innerHTML=`<article class="recipe-detail format-detail"><div class="detail-visual"><div class="eyebrow">FORMAT / ${esc((s?.name||'').toUpperCase())}</div><figure class="format-figure"><a href="${base}preview.svg" target="_blank" rel="noopener" aria-label="Enlarge ${esc(f.name)}"><img src="${base}preview.svg" alt="${esc(f.name)}, drawn by its Python template from synthetic example data" width="${w*4}" height="${h*4}"></a></figure><blockquote>${esc(f.question)}</blockquote><div class="detail-family">Common in: ${esc(fieldText(f))}</div><p class="preview-disclaimer">Synthetic example · ${w} × ${h} mm · <a target="_blank" rel="noopener" href="${base}preview.svg">Enlarge preview</a></p></div><div class="detail-info"><div class="card-eyebrow"><span class="status-dot tested"></span>Python and R templates</div><h2 id="detail-title">${esc(f.name)}</h2><p class="detail-summary">${esc(f.summary)}</p>
 <div class="template-actions"><a class="button button-primary" href="./downloads/formats/${esc(f.id)}.zip" download>Download ZIP</a>
 <button class="text-button" type="button" data-plan="${esc(f.id)}">Compare formats</button>
 <button class="text-button" type="button" data-draft-caption>Draft a caption</button></div>
 <p class="template-note">Python, R, example data, preview and setup guide</p><h3>Use it when</h3><p>${esc(f.use_when)}</p><h3>Avoid it when</h3><p>${esc(f.avoid_when)}</p><h3>Your data</h3><p>${esc(f.data.unit)}.</p><div class="table-scroll"><table class="data-table"><thead><tr><th scope="col">Column or file</th><th scope="col">Type</th><th scope="col">Meaning</th></tr></thead><tbody>${f.data.columns.map(c=>`<tr><td><code>${esc(c.name)}</code></td><td>${esc(c.type)}</td><td>${esc(c.meaning)}</td></tr>`).join('')}</tbody></table></div><div class="detail-limit"><h3>Read it carefully</h3><ul>${f.pitfalls.map(p=>`<li>${esc(p)}</li>`).join('')}</ul></div><h3>Say in the caption</h3><ul class="detail-list">${f.caption.map(c=>`<li>${esc(c)}</li>`).join('')}</ul>
 <details id="caption-editor"></details>
 <h3>Templates</h3><div class="file-list">${files.map(file=>`<a class="file-chip" href="${base}${encodeURIComponent(file)}" download>${esc(file)}</a>`).join('')}</div><p class="template-note">Run <code>python plot.py</code> (needs ${esc(f.requires.python.join(', '))}) or <code>Rscript plot.R</code> (needs ${esc(f.requires.r.join(', '))}) inside the folder. Replace the example files with your own tables in the same shape.</p><div class="code-tabs" role="group" aria-label="Show template code"><button type="button" data-code="plot.py" aria-pressed="false">Show Python</button><button type="button" data-code="plot.R" aria-pressed="false">Show R</button></div><div class="code-panel" hidden><div class="code-head"><span class="code-name"></span><button type="button" class="text-button" data-copy-code>Copy code</button></div><pre tabindex="0"><code></code></pre></div>${used.length?`<h3>Applied in biology</h3><div class="chip-list">${used.map(e=>`<button type="button" class="chip" data-open="${e.id}">${e.id} · ${esc(e.name)}</button>`).join('')}</div>`:''}${related.length?`<h3>Related formats</h3><div class="chip-list">${related.map(r=>`<button type="button" class="chip" data-open-format="${esc(r.id)}">${esc(r.name)}</button>`).join('')}</div>`:''}<h3>Sources</h3>${f.references.length?`<ul class="detail-references">${f.references.map(referenceLink).join('')}</ul>`:'<p>No single method source is cited for this general form. The pitfalls and caption checks above carry its guidance.</p>'}<div class="detail-actions"><button type="button" class="button button-primary" data-save="${esc(f.id)}" aria-pressed="${saved.has(f.id)}">Save to shortlist +</button><button type="button" class="button button-outline" data-download-format="${esc(f.id)}">Guide .md</button><a class="text-button" href="${REPO_URL}/tree/main/library/${encodeURIComponent(f.id)}" target="_blank" rel="noopener noreferrer">Folder on GitHub</a><button type="button" class="text-button" id="copy-recipe-link">Copy link</button></div></div></article>`;
 mountCaption($('#caption-editor'),f,{download,toast});
 updateSavedControls();if(history)updateURL({push:true});
 showDialog();
}
async function showCode(button){
 const f=formats.find(f=>f.id===current?.id);if(!f)return;
 const file=button.dataset.code,panel=$('.code-panel');
 const wasOpen=button.getAttribute('aria-pressed')==='true';
 $$('[data-code]').forEach(b=>b.setAttribute('aria-pressed','false'));
 if(wasOpen){panel.hidden=true;return;}
 button.setAttribute('aria-pressed','true');
 panel.hidden=false;panel.querySelector('.code-name').textContent=`library/${f.id}/${file}`;
 const code=panel.querySelector('code'),copy=panel.querySelector('[data-copy-code]');
 const active=()=>current?.id===f.id&&button.getAttribute('aria-pressed')==='true';
 copy.disabled=true;
 const key=`${f.id}/${file}`;
 if(!codeCache.has(key)){
  code.textContent='Loading…';
  try{const r=await fetch(folder(f)+file);if(!r.ok)throw new Error(r.status);codeCache.set(key,await r.text());}
  catch{if(active())code.textContent='The code could not be loaded here. Download the file above or open the folder on GitHub.';return;}
 }
 if(active()){code.textContent=codeCache.get(key);copy.disabled=false;}
}
function closeDetail({history=true}={}){
 current=null;if(dialog.open){dialog.close();document.body.append($('#toast'));}document.body.classList.remove('dialog-open');if(history)updateURL();
}
function download(content,name,type='text/markdown;charset=utf-8'){
 const blob=new Blob([content],{type}),url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);
}
function sourceButton(id){
 const buttons=[];
 for(const [view,items] of [['recipes',entries],['formats',formats]]){
  const count=items.filter(item=>item.references.some(r=>r.id===id)).length;
  if(count)buttons.push(`<button type="button" class="text-button source-link" data-source="${esc(id)}" data-library="${view}">Explore ${count} ${count===1?view.slice(0,-1):view}</button>`);
 }
 return buttons.join(' ');
}
function renderReferences(){
 const q=$('#reading-search')?.value || '';
 const selected=filterReferences(references,referenceFilter,q);
 const result=$('#reference-count');
 if(result)result.textContent=selected.length
   ? `${selected.length} ${selected.length===1?'source':'sources'}`
   : 'No matching sources. Try a shorter search or choose All.';
 const shown=allReferences?selected:selected.slice(0,6);
 $('#reference-list').innerHTML=shown.map(r=>`<article class="reference-item"><div class="reference-meta"><span>${esc(r.journal.toUpperCase())} / ${r.year}</span><span>${r.id}</span></div><h3><a href="${safeURL(r.url)}" target="_blank" rel="noopener noreferrer">${esc(r.title)}</a></h3><p class="reference-author">${esc(r.authors)} · ${esc(r.scope)}</p><details><summary>${r.id.startsWith('M')?'Method and checks':'Figures to explore'}</summary><p>${esc(r.figures)}</p><p>${esc(r.lesson)}</p><p class="reference-check">Checked: ${esc(r.verification)}</p><a href="${safeURL(r.access_url||r.url)}" target="_blank" rel="noopener noreferrer">Open article or manuscript</a></details>${sourceButton(r.id)}</article>`).join('');
 $('#more-references').hidden=selected.length<=6;$('#more-references').textContent=allReferences?'Show fewer references':`Show all ${selected.length} references`;
 $$('[data-references]').forEach(b=>{const on=b.dataset.references===referenceFilter;b.classList.toggle('is-active',on);b.setAttribute('aria-pressed',String(on));});
}
function renderDecorations(){
 const mounts={'collection-community':'ORD01','collection-genomes':'GEN02','collection-connections':'NET01'};
 for(const[id,recipe]of Object.entries(mounts))$('#'+id).innerHTML=previewSVG(recipe,{decorative:true});
}
function wireEvents(){
 document.addEventListener('click',event=>{
  const target=event.target instanceof Element?event.target.closest('button'):null;if(!target)return;
  const d=target.dataset;
  if('open' in d)openRecipe(d.open);
  else if('openFormat' in d)openFormat(d.openFormat);
  else if('plan' in d){
   closeDetail();
   planner.select(d.plan,undefined,{push:true});
   $('#plan-structure').focus({preventScroll:true});
   $('#planner').scrollIntoView({behavior:reducedMotion()?'auto':'smooth'});
  }
  else if('draftCaption' in d){
   const editor=$('#caption-editor');
   editor.open=true;
   editor.querySelector('textarea').focus({preventScroll:true});
   editor.scrollIntoView({block:'start',behavior:reducedMotion()?'instant':'smooth'});
  }
  else if('specimenCsv' in d)download(specimenCSV(),'synthetic-cell-lengths.csv','text/csv;charset=utf-8');
  else if('source' in d)changeState({...defaultState(d.library),source:d.source},{scroll:true});
  else if('save' in d)toggleSaved(d.save);
  else if('view' in d){if(d.view!==state.view)switchView(d.view);}
  else if('category' in d){changeState(state.view==='formats'?{structure:d.category}:{family:d.category});if(window.matchMedia('(max-width:700px)').matches)$('#category-details').open=false;}
  else if('quick' in d)changeState({quick:d.quick,collection:''});
  else if('collection' in d){changeState({...defaultState('recipes'),collection:d.collection},{scroll:true});}
  else if('reset' in d)resetFilters();
  else if('download' in d){const e=entries.find(e=>e.id===d.download);download(recipeMarkdown(e,references,formats),e.id+'-visualization-recipe.md');}
  else if('downloadFormat' in d){const f=formats.find(f=>f.id===d.downloadFormat);download(formatMarkdown(f,references,structures),f.id+'-format-guide.md');}
  else if('references' in d){referenceFilter=d.references;allReferences=false;renderReferences();}
  else if('code' in d)showCode(target);
  else if('copyCode' in d){const text=$('.code-panel code')?.textContent||'';if(!navigator.clipboard){toast('Select the code and copy it manually.');return;}navigator.clipboard.writeText(text).then(()=>toast('Code copied.'),()=>toast('Select the code to copy it.'));}
 });
 $('#search').addEventListener('input',e=>{const q=e.target.value;clearTimeout(searchTimer);searchTimer=setTimeout(()=>changeState({q},{push:false}),160);});
 $('#sort').addEventListener('change',e=>changeState({sort:e.target.value}));
 $('#journal').addEventListener('change',e=>changeState({journal:e.target.value,source:''}));
 $('#field').addEventListener('change',e=>changeState({field:e.target.value}));
 $('#reset-filters').addEventListener('click',resetFilters);
 $('#load-more').addEventListener('click',()=>{visibleCount+=12;renderGallery({animate:true});});
 $('#export-shortlist').addEventListener('click',()=>{
  const recipes=entries.filter(e=>saved.has(e.id)),picked=formats.filter(f=>saved.has(f.id));
  download(shortlistMarkdown(recipes,references,picked,formats,structures),'visualization-shortlist.md');
  toast(`Exported ${recipes.length+picked.length} saved items.`);
 });
 $('#close-dialog').addEventListener('click',()=>closeDetail());
 dialog.addEventListener('cancel',e=>{e.preventDefault();closeDetail();});
 dialog.addEventListener('click',e=>{if(e.target===dialog){const box=dialog.getBoundingClientRect();if(e.clientX<box.left||e.clientX>box.right||e.clientY<box.top||e.clientY>box.bottom)closeDetail();}});
 dialog.addEventListener('click',async e=>{if(e.target.closest('#copy-recipe-link')){
  const url=new URL(`?${current.type}=${current.id}#library`,location.href);
  try{await navigator.clipboard.writeText(url.href);toast('Link copied.');}catch{toast('The shareable link is in your address bar.');}}});
 $('#reading-search')?.addEventListener('input',()=>{allReferences=false;renderReferences();});
 $('#more-references').addEventListener('click',()=>{allReferences=!allReferences;renderReferences();});
 document.addEventListener('keydown',e=>{if(e.key==='/'&&!dialog.open&&!['INPUT','TEXTAREA','SELECT'].includes(document.activeElement?.tagName)&&!e.metaKey&&!e.ctrlKey&&!e.altKey){e.preventDefault();$('#search').focus();}});
 window.addEventListener('popstate',()=>{clearTimeout(searchTimer);planner.restore();const item=readLocation();visibleCount=12;renderGallery();if(item)openItem(item,{history:false});else closeDetail({history:false});});
 const narrow=window.matchMedia('(max-width:700px)');$('#category-details').open=!narrow.matches;narrow.addEventListener('change',e=>{$('#category-details').open=!e.matches;});
}
function openItem(item,options){if(item.type==='format')openFormat(item.id,options);else openRecipe(item.id,options);}
async function initialize(){
 const specimen=$('#specimen');
 if(specimen)mountSpecimen(specimen,{reducedMotion:reducedMotion()});
 renderDecorations();
 initHeader();initScrollSpy();initReveal();initCounters();
 try{
  const[catalogue,refs,geography,library]=await Promise.all([readJSON('./data/catalogue.json'),readJSON('./data/references.json'),readJSON('./assets/world-path.json'),readJSON('./data/formats.json')]);
  if(!Array.isArray(catalogue.entries)||!Array.isArray(refs)||!Array.isArray(library.formats))throw new Error('The library data has an unexpected format.');
  entries=catalogue.entries;references=refs;formats=library.formats;structures=library.structures;fields=library.fields;setWorld(geography.paths);
  saved=loadSaved(storage,new Set([...entries.map(e=>e.id),...formats.map(f=>f.id)]));
  $('#field').innerHTML='<option value="">All fields</option>'+fields.map(f=>`<option value="${esc(f.id)}">${esc(f.name)}</option>`).join('');
  const cited=new Set(entries.flatMap(e=>e.references.map(r=>r.id)));
  journals=[...new Set(references.filter(r=>cited.has(r.id)).map(r=>r.journal))];
  $('#journal').innerHTML='<option value="">All journals</option>'+journals.map(j=>`<option value="${esc(j)}">${esc(j)}</option>`).join('');
  planner=mountPlanner($('#planner'),formats,structures,{download,toast});
  const item=readLocation();
  wireEvents();renderGallery();renderReferences();
  // Planner and gallery heights change when their data arrive. Re-align deep
  // links after layout so that narrow screens land on the requested section.
  const section=document.getElementById(location.hash.slice(1));
  if(section&&section.closest('main')){
   const align=()=>section.scrollIntoView({block:'start',behavior:'instant'});
   align();
   const y=window.scrollY;
   document.fonts?.ready.then(()=>{if(window.scrollY===y&&location.hash==='#'+section.id)align();});
  }
  if(item)openItem(item,{history:false});
 }catch(error){
  console.error('Library initialization failed:',error);
  $('#results-label').textContent='The interactive library could not load.';
  $('#gallery').innerHTML='<div class="load-error" role="alert"><h3>Let’s take another route.</h3><p>Refresh this page, or <a href="./downloads/visualization-catalogue.md">read the recipe catalogue</a>. All formats are also available as <a href="./data/formats.json">downloadable JSON</a>, with templates on <a href="'+REPO_URL+'/tree/main/library">GitHub</a>.</p></div>';
 }
}
export const ready=initialize();
