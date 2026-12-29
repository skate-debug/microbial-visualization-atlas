import {previewSVG,setWorld,escapeText as esc} from './previews.js';
import {COLLECTIONS,CATEGORY_LABELS,EVIDENCE,REPO_URL,prefixOf,filterEntries,filterReferences,filterFormats,loadSaved,persistSaved,recipeMarkdown,formatMarkdown,shortlistMarkdown} from './catalogue-core.js';
import {mountCaption} from './caption.js';
import {mountPlanner} from './planner.js';
import {mountSpecimen,specimenCSV} from './hero.js';
import {reducedMotion,initHeader,initScrollSpy,snapshot,playFlip,pulse} from './motion.js';
import {initI18n,t,applyStatic,onLanguageChange,localizeFormat,localizeRecipe,localizeStructure,localizeField,localizeReference,categoryLabel,evidenceLabel,collectionText,familyLabel,searchBlob,currentLang} from './i18n.js';

const $=s=>document.querySelector(s);
const $$=s=>[...document.querySelectorAll(s)];
const bookmark='<svg viewBox="0 0 16 19" fill="none" stroke="currentColor" stroke-width="1.2" aria-hidden="true"><path d="M3 2.5h10v14l-5-3-5 3z"/></svg>';
const QUICK={formats:[['all','quick_all_formats'],['saved','quick_saved']],recipes:[['all','quick_all_recipes'],['starter','quick_starter'],['direct','quick_direct'],['saved','quick_saved']]};
const SORTS={formats:[['library','sort_library'],['az','sort_az']],recipes:[['curated','sort_curated'],['az','sort_az'],['id','sort_id']]};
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
const structureOf=id=>localizeStructure(structures.find(s=>s.id===id)||{id,name:id});
const fieldName=id=>localizeField(fields.find(x=>x.id===id)||{id,name:id}).name;
const fieldText=f=>f.fields.includes('all')?t('all_fields'):f.fields.map(fieldName).join(currentLang()==='zh-CN'?'、':', ');
const fieldShort=f=>{if(f.fields.includes('all'))return t('all_fields');const names=f.fields.map(fieldName);return names.length>2?`${names.slice(0,2).join(currentLang()==='zh-CN'?'、':', ')} +${names.length-2}`:names.join(currentLang()==='zh-CN'?'、':', ');};
const folder=f=>`./library/${encodeURIComponent(f.id)}/`;
const shownFormat=f=>localizeFormat(f);
const shownRecipe=e=>localizeRecipe(e);
const shownRef=r=>localizeReference(r);
function statusHTML(e){return `<span class="status-dot ${esc(e.evidence_status)}"></span>${esc(evidenceLabel(e.evidence_status,EVIDENCE[e.evidence_status]))}`;}
function saveButton(id,name){const on=saved.has(id);return `<button type="button" class="save-recipe ${on?'is-saved':''}" data-save="${esc(id)}" aria-label="${esc(t(on?'remove_item':'save_item',{name}))}" aria-pressed="${on}">${bookmark}</button>`;}

function recipeCardHTML(e,index){
 const item=shownRecipe(e);
 const family=categoryLabel(prefixOf(e.id),CATEGORY_LABELS[prefixOf(e.id)]||item.family);
 return `<article class="gallery-card" data-recipe-id="${e.id}">${saveButton(e.id,item.name)}<button type="button" class="preview-open" data-open="${e.id}" aria-label="${esc(t('explore_item',{name:item.name}))}"><div class="card-preview theme-${index%5}"><span class="preview-id">${e.id}</span>${previewSVG(e.id,{decorative:true})}</div></button><div class="card-copy"><div class="card-eyebrow">${statusHTML(e)}</div><h3><button type="button" class="card-title" data-open="${e.id}">${esc(item.name)}</button></h3><p class="card-question">${esc(item.question)}</p><div class="card-footer"><span>${esc(family)}</span><span>${e.priority==='starter'?t('starter'):t('specialist')}</span></div></div></article>`;
}
function formatCardHTML(f,index){
 const item=shownFormat(f),s=structureOf(f.structure),[w,h]=f.size_mm;
 return `<article class="gallery-card format-card" data-format-id="${esc(f.id)}">${saveButton(f.id,item.name)}<button type="button" class="preview-open" data-open-format="${esc(f.id)}" aria-label="${esc(t('explore_item',{name:item.name}))}"><div class="card-preview format-preview theme-${index%5}"><img src="${folder(f)}preview.svg" alt="" width="${w*4}" height="${h*4}" loading="lazy" decoding="async"></div></button><div class="card-copy"><div class="card-eyebrow"><span class="status-dot tested"></span>${esc(s?.name||f.structure)}</div><h3><button type="button" class="card-title" data-open-format="${esc(f.id)}">${esc(item.name)}</button></h3><p class="card-question">${esc(item.question)}</p><div class="card-footer"><span title="${esc(fieldText(f))}">${esc(fieldShort(f))}</span><span>${t('python_r')}</span></div></div></article>`;
}

function keepLang(url){
 const lang=new URLSearchParams(location.search).get('lang')|| (currentLang()==='zh-CN'?'zh-CN':'');
 if(lang==='zh-CN')url.searchParams.set('lang','zh-CN');
 else url.searchParams.delete('lang');
}
function updateURL({push=false,anchor}={}){
 const url=new URL(window.location.href);
 for(const key of [...url.searchParams.keys()])if(!['plan','compare','lang'].includes(key))url.searchParams.delete(key);
 if(state.view==='recipes'||state.source||current?.type==='recipe')url.searchParams.set('library',state.view);
 for(const key of ['q','structure','field','family','journal','source','collection'])if(state[key])url.searchParams.set(key,state[key]);
 if(state.quick!=='all')url.searchParams.set('quick',state.quick);
 if(state.sort!==defaultState(state.view).sort)url.searchParams.set('sort',state.sort);
 if(current)url.searchParams.set(current.type,current.id);
 keepLang(url);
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
 $('#quick-filters').innerHTML=QUICK[state.view].map(([id,key])=>`<button type="button" data-quick="${id}" class="${state.quick===id?'is-active':''}" aria-pressed="${state.quick===id}">${t(key)}${id==='saved'?` <span id="saved-count">${saved.size}</span>`:''}</button>`).join('');
 $('#sort').innerHTML=SORTS[state.view].map(([id,key])=>`<option value="${id}">${t(key)}</option>`).join('');
 $('#sort').value=state.sort;
 $('#field-wrap').hidden=!formatsView;
 $('#field').innerHTML=`<option value="">${t('all_fields')}</option>`+fields.map(f=>`<option value="${esc(f.id)}">${esc(localizeField(f).name)}</option>`).join('');
 $('#field').value=state.field;
 $('#journal-wrap').hidden=formatsView;
 $('#journal').value=state.journal;
 $('#category-heading').textContent=formatsView?t('structures'):t('themes');
 const link=$('#data-download');
 link.href=formatsView?'./data/formats.json':'./data/catalogue.json';
 link.setAttribute('download',formatsView?'research-visualization-formats.json':'research-visualization-recipes.json');
 link.querySelector('[data-i18n], span').textContent=formatsView?t('download_formats'):t('download_recipes');
 $('#data-download-note').textContent=formatsView?t('json_formats',{n:formats.length}):t('json_recipes',{n:entries.length});
 $('#search').placeholder=formatsView?t('search_formats'):t('search_recipes');
 $('#gallery-note').textContent=formatsView?t('gallery_formats'):t('gallery_recipes');
}
function renderCategories(){
 const button=(id,name,count,active)=>`<button class="category-button ${active?'is-active':''}" type="button" data-category="${esc(id)}" aria-pressed="${active}"><span>${esc(name)}</span><span>${count}</span></button>`;
 if(state.view==='formats'){
  const available=filterFormats(formats,{...state,structure:''},saved,structures),counts=new Map();
  for(const f of available)counts.set(f.structure,(counts.get(f.structure)||0)+1);
  $('#category-list').innerHTML=button('','',available.length,!state.structure).replace('<span></span>',`<span>${t('all_structures')}</span>`)+structures.map(s=>button(s.id,localizeStructure(s).name,counts.get(s.id)||0,state.structure===s.id)).join('');
 }else{
  const available=filterEntries(entries,{...state,family:''},saved,references),counts=new Map();
  for(const e of available){const p=prefixOf(e.id);counts.set(p,(counts.get(p)||0)+1);}
  $('#category-list').innerHTML=button('','',available.length,!state.family).replace('<span></span>',`<span>${t('all_themes')}</span>`)+Object.entries(CATEGORY_LABELS).map(([id,name])=>button(id,categoryLabel(id,name),counts.get(id)||0,state.family===id)).join('');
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
 const noun=formatsView?t('noun_formats'):t('noun_recipes');
 const scopeBits=formatsView?[structureOf(state.structure)?.name,state.field?fieldName(state.field):''].filter(Boolean):[state.family?categoryLabel(state.family,CATEGORY_LABELS[state.family]):'',state.journal].filter(Boolean);
 const scope=scopeBits.length?' · '+scopeBits.join(' · '):'';
 $('#results-label').textContent=filtered.length?t('showing',{shown:shown.length,total:filtered.length,noun,scope}):t('none_found',{noun});
 $('#load-more').hidden=shown.length>=filtered.length;
 $('#load-more').textContent=t('show_n_more',{n:Math.min(12,filtered.length-shown.length),noun});
 $('#empty-state').hidden=!!filtered.length;
 $('#empty-message').textContent=state.quick==='saved'&&!saved.size?t('empty_saved'):t('empty_broader');
 const active=state.q||state.structure||state.field||state.family||state.journal||state.source||state.quick!=='all'||state.collection||state.sort!==defaultState(state.view).sort;
 $('#reset-filters').hidden=!active;
 const source=references.find(r=>r.id===state.source);
 $('#active-collection').hidden=!state.collection&&!source;
 if(source)$('#active-collection').textContent=t('citing',{kind:formatsView?t('noun_formats'):t('noun_recipes'),authors:source.authors,year:source.year,title:source.title});
 if(state.collection){const c=collectionText(state.collection,COLLECTIONS[state.collection]);$('#active-collection').textContent=`${c.title} — ${c.description}`;}
 $('#search').value=state.q;
 updateSavedControls();renderCategories();
 playFlip(gallery,before,cardKey);
}
function updateSavedControls(){
 const local=(state.view==='formats'?formats:entries).filter(x=>saved.has(x.id)).length;
 if($('#saved-count'))$('#saved-count').textContent=local;
 if(state.quick==='saved'&&saved.size&&!local)$('#empty-message').textContent=t('empty_switch',{view:state.view==='formats'?t('view_recipes'):t('view_formats')});
 $('#export-shortlist').textContent=saved.size?`${t('export_shortlist')} (${saved.size})`:t('export_shortlist');
 $('#export-shortlist').disabled=!saved.size;
 $$('[data-save]').forEach(b=>{const id=b.dataset.save,raw=entries.find(e=>e.id===id)||formats.find(f=>f.id===id),item=raw?(raw.question&&raw.summary?shownFormat(raw):shownRecipe(raw)):null,on=saved.has(id);if(!item)return;b.classList.toggle('is-saved',on);b.setAttribute('aria-pressed',String(on));if(b.classList.contains('save-recipe'))b.setAttribute('aria-label',t(on?'remove_item':'save_item',{name:item.name}));else b.innerHTML=`${on?t('saved_shortlist'):t('save_shortlist')} <span aria-hidden="true">${on?'✓':'+'}</span>`;});
}
function toggleSaved(id){
 if(!entries.some(e=>e.id===id)&&!formats.some(f=>f.id===id))return;
 const wasSaved=saved.has(id);wasSaved?saved.delete(id):saved.add(id);
 const persisted=persistSaved(storage,saved);
 if(state.quick==='saved')renderGallery({animate:true});else updateSavedControls();
 $$(`[data-save="${CSS.escape(id)}"]`).forEach(pulse);
 toast(wasSaved?t('removed_toast'):persisted?t('saved_toast'):t('saved_tab'));
}
function changeState(patch,{push=true,scroll=false}={}){
 clearTimeout(searchTimer);state={...state,...patch};visibleCount=12;updateURL({push,anchor:'library'});renderGallery({animate:true});
 if(scroll)$('#library').scrollIntoView({behavior:reducedMotion()?'auto':'smooth'});
}
function switchView(view,extra={}){changeState({...defaultState(view),q:state.q,quick:state.quick==='saved'?'saved':'all',...extra});}
function resetFilters(){changeState(defaultState(state.view));}
function locatorText(locator){
 if(currentLang()!=='zh-CN')return locator;
 return String(locator).replaceAll('Extended Data Fig.','扩展数据图').replaceAll('Fig.','图').replaceAll('Bin-width rule','组距规则');
}
function typeText(type){
 if(currentLang()!=='zh-CN')return type;
 return ({number:'数值',integer:'整数',string:'文本',category:'类别',boolean:'布尔值'}[type]||type);
}
function referenceLink(ref){const r=references.find(r=>r.id===ref.id);if(!r)return'';return `<li><a href="${safeURL(r.url)}" target="_blank" rel="noopener noreferrer">${esc(r.authors)} (${r.year}) · ${esc(r.journal)}</a><small>${esc(locatorText(ref.locator))}</small></li>`;}

function showDialog(){
 if(!dialog.open){dialog.append($('#toast'));dialog.showModal();document.body.classList.add('dialog-open');}
 else if(!reducedMotion())$('#recipe-content').animate?.([{opacity:0,transform:'translateY(8px)'},{opacity:1,transform:'none'}],{duration:260,easing:'ease-out'});
 dialog.scrollTop=0;$('#close-dialog').focus({preventScroll:true});
}
function openRecipe(id,{history=true}={}){
 const raw=entries.find(e=>e.id===id);if(!raw){toast(t('missing_recipe'));return;}
 const e=shownRecipe(raw);
 current={type:'recipe',id};
 const built=(raw.formats||[]).map(fid=>formats.find(f=>f.id===fid)).filter(Boolean).map(shownFormat);
 $('#recipe-content').innerHTML=`<article class="recipe-detail"><div class="detail-visual"><div class="eyebrow">${esc(t('recipe_kicker',{id:raw.id,family:categoryLabel(prefixOf(id),CATEGORY_LABELS[prefixOf(id)])}))}</div>${previewSVG(id,{label:e.name})}<blockquote>${esc(e.question)}</blockquote><div class="detail-family">${esc(familyLabel(e.family))}</div><p class="preview-disclaimer">${t('synthetic_recipe')}</p></div><div class="detail-info"><div class="card-eyebrow">${statusHTML(raw)}</div><h2 id="detail-title">${esc(e.name)}</h2><h3>${t('what_you_need')}</h3><p>${esc(e.minimum_data)}.</p><h3>${t('make_it_clear')}</h3><p>${esc(e.design_tip)}.</p><div class="detail-limit"><h3>${t('read_carefully')}</h3><p>${esc(e.interpretation_limit)}.</p></div>${built.length?`<h3>${t('built_from')}</h3><div class="chip-list">${built.map(f=>`<button type="button" class="chip" data-open-format="${esc(f.id)}">${esc(f.name)}</button>`).join('')}</div><p class="template-note">${t('built_from_note')}</p>`:''}<h3>${t('follow_evidence')}</h3>${raw.references.length?`<ul class="detail-references">${raw.references.map(referenceLink).join('')}</ul>`:`<p>${t('no_example')}</p>`}<div class="detail-actions"><button type="button" class="button button-primary" data-save="${raw.id}" aria-pressed="${saved.has(id)}">${t('save_shortlist')} +</button><button type="button" class="button button-outline" data-download="${raw.id}">${t('recipe_md')}</button><button type="button" class="text-button" id="copy-recipe-link">${t('copy_link')}</button></div></div></article>`;
 updateSavedControls();if(history)updateURL({push:true});
 showDialog();
}
function openFormat(id,{history=true}={}){
 const raw=formats.find(f=>f.id===id);if(!raw){toast(t('missing_format'));return;}
 const f=shownFormat(raw);
 current={type:'format',id};
 const s=structureOf(raw.structure),base=folder(raw),[w,h]=raw.size_mm;
 const used=entries.filter(e=>(e.formats||[]).includes(raw.id)).map(shownRecipe);
 const related=raw.related.map(r=>formats.find(x=>x.id===r)).filter(Boolean).map(shownFormat);
 const files=['plot.py','plot.R',...raw.files];
 $('#recipe-content').innerHTML=`<article class="recipe-detail format-detail"><div class="detail-visual"><div class="eyebrow">${esc(t('format_kicker',{structure:s?.name||''}))}</div><figure class="format-figure"><a href="${base}preview.svg" target="_blank" rel="noopener" aria-label="${esc(t('enlarge',{name:f.name}))}"><img src="${base}preview.svg" alt="${esc(t('format_alt',{name:f.name}))}" width="${w*4}" height="${h*4}"></a></figure><blockquote>${esc(f.question)}</blockquote><div class="detail-family">${esc(t('common_in',{fields:fieldText(raw)}))}</div><p class="preview-disclaimer">${esc(t('synthetic_size',{w,h}))} · <a target="_blank" rel="noopener" href="${base}preview.svg">${t('enlarge_preview')}</a></p></div><div class="detail-info"><div class="card-eyebrow"><span class="status-dot tested"></span>${t('templates_python_r')}</div><h2 id="detail-title">${esc(f.name)}</h2><p class="detail-summary">${esc(f.summary)}</p>
 <div class="template-actions"><a class="button button-primary" href="./downloads/formats/${esc(raw.id)}.zip" download>${t('download_zip')}</a>
 <button class="text-button" type="button" data-plan="${esc(raw.id)}">${t('compare_formats')}</button>
 <button class="text-button" type="button" data-draft-caption>${t('draft_caption')}</button></div>
 <p class="template-note">${t('zip_contents')}</p><h3>${t('use_when')}</h3><p>${esc(f.use_when)}</p><h3>${t('avoid_when')}</h3><p>${esc(f.avoid_when)}</p><h3>${t('your_data')}</h3><p>${esc(f.data.unit)}.</p><div class="table-scroll"><table class="data-table"><thead><tr><th scope="col">${t('col_name')}</th><th scope="col">${t('col_type')}</th><th scope="col">${t('col_meaning')}</th></tr></thead><tbody>${f.data.columns.map(c=>`<tr><td><code>${esc(c.name)}</code></td><td>${esc(typeText(c.type))}</td><td>${esc(c.meaning)}</td></tr>`).join('')}</tbody></table></div><div class="detail-limit"><h3>${t('read_carefully')}</h3><ul>${f.pitfalls.map(p=>`<li>${esc(p)}</li>`).join('')}</ul></div><h3>${t('say_caption')}</h3><ul class="detail-list">${f.caption.map(c=>`<li>${esc(c)}</li>`).join('')}</ul>
 <details id="caption-editor"></details>
 <h3>${t('templates')}</h3><div class="file-list">${files.map(file=>`<a class="file-chip" href="${base}${encodeURIComponent(file)}" download>${esc(file)}</a>`).join('')}</div><p class="template-note">${t('run_templates',{python:esc(raw.requires.python.join(', ')),r:esc(raw.requires.r.join(', '))})}</p><div class="code-tabs" role="group" aria-label="${t('show_code')}"><button type="button" data-code="plot.py" aria-pressed="false">${t('show_python')}</button><button type="button" data-code="plot.R" aria-pressed="false">${t('show_r')}</button></div><div class="code-panel" hidden><div class="code-head"><span class="code-name"></span><button type="button" class="text-button" data-copy-code>${t('copy_code')}</button></div><pre tabindex="0"><code></code></pre></div>${used.length?`<h3>${t('applied_biology')}</h3><div class="chip-list">${used.map(e=>`<button type="button" class="chip" data-open="${e.id}">${e.id} · ${esc(e.name)}</button>`).join('')}</div>`:''}${related.length?`<h3>${t('related_formats')}</h3><div class="chip-list">${related.map(r=>`<button type="button" class="chip" data-open-format="${esc(r.id)}">${esc(r.name)}</button>`).join('')}</div>`:''}<h3>${t('sources')}</h3>${raw.references.length?`<ul class="detail-references">${raw.references.map(referenceLink).join('')}</ul>`:`<p>${t('no_method_source')}</p>`}<div class="detail-actions"><button type="button" class="button button-primary" data-save="${esc(raw.id)}" aria-pressed="${saved.has(raw.id)}">${t('save_shortlist')} +</button><button type="button" class="button button-outline" data-download-format="${esc(raw.id)}">${t('guide_md')}</button><a class="text-button" href="${REPO_URL}/tree/main/library/${encodeURIComponent(raw.id)}" target="_blank" rel="noopener noreferrer">${t('folder_github')}</a><button type="button" class="text-button" id="copy-recipe-link">${t('copy_link')}</button></div></div></article>`;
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
  code.textContent=t('loading_code');
  try{const r=await fetch(folder(f)+file);if(!r.ok)throw new Error(r.status);codeCache.set(key,await r.text());}
  catch{if(active())code.textContent=t('code_failed');return;}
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
  if(count)buttons.push(`<button type="button" class="text-button source-link" data-source="${esc(id)}" data-library="${view}">${t('explore_n',{n:count,noun:view==='recipes'?t('noun_recipes'):t('noun_formats')})}</button>`);
 }
 return buttons.join(' ');
}
function renderReferences(){
 const q=$('#reading-search')?.value || '';
 const selected=filterReferences(references,referenceFilter,q);
 const result=$('#reference-count');
 if(result)result.textContent=selected.length
   ? t(selected.length===1?'source_n':'sources_n',{n:selected.length})
   : t('no_sources');
 const shown=allReferences?selected:selected.slice(0,6);
 $('#reference-list').innerHTML=shown.map(raw=>{const r=shownRef(raw);return `<article class="reference-item"><div class="reference-meta"><span>${esc(r.journal.toUpperCase())} / ${r.year}</span><span>${r.id}</span></div><h3><a href="${safeURL(r.url)}" target="_blank" rel="noopener noreferrer">${esc(r.title)}</a></h3><p class="reference-author">${esc(r.authors)} · ${esc(r.scope)}</p><details><summary>${r.id.startsWith('M')?t('method_checks'):t('figures_explore')}</summary><p>${esc(r.figures)}</p><p>${esc(r.lesson)}</p><p class="reference-check">${esc(t('checked',{text:r.verification}))}</p><a href="${safeURL(r.access_url||r.url)}" target="_blank" rel="noopener noreferrer">${t('open_article')}</a></details>${sourceButton(r.id)}</article>`;}).join('');
 $('#more-references').hidden=selected.length<=6;$('#more-references').textContent=allReferences?t('show_fewer_refs'):t('show_n_refs',{n:selected.length});
 $$('[data-references]').forEach(b=>{const on=b.dataset.references===referenceFilter;b.classList.toggle('is-active',on);b.setAttribute('aria-pressed',String(on));});
}
function renderDecorations(){
 const mounts={'collection-community':'ORD01','collection-genomes':'GEN02','collection-connections':'NET01'};
 for(const[id,recipe]of Object.entries(mounts))$('#'+id).innerHTML=previewSVG(recipe,{decorative:true});
}
function refreshLanguage(){
 applyStatic();
 const specimen=$('#specimen');
 if(specimen)mountSpecimen(specimen,{reducedMotion:reducedMotion()});
 if(formats.length){
  $('#journal').innerHTML=`<option value="">${t('all_journals')}</option>`+journals.map(j=>`<option value="${esc(j)}">${esc(j)}</option>`).join('');
  planner?.restore();
  renderGallery();
  renderReferences();
  if(current)openItem(current,{history:false});
 }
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
  else if('download' in d){const e=shownRecipe(entries.find(e=>e.id===d.download));download(recipeMarkdown(e,references,formats.map(shownFormat)),e.id+'-visualization-recipe.md');}
  else if('downloadFormat' in d){const f=shownFormat(formats.find(f=>f.id===d.downloadFormat));download(formatMarkdown(f,references,structures.map(localizeStructure)),f.id+'-format-guide.md');}
  else if('references' in d){referenceFilter=d.references;allReferences=false;renderReferences();}
  else if('code' in d)showCode(target);
  else if('copyCode' in d){const text=$('.code-panel code')?.textContent||'';if(!navigator.clipboard){toast(t('copy_code_manual'));return;}navigator.clipboard.writeText(text).then(()=>toast(t('code_copied')),()=>toast(t('copy_code_select')));}
 });
 $('#search').addEventListener('input',e=>{const q=e.target.value;clearTimeout(searchTimer);searchTimer=setTimeout(()=>changeState({q},{push:false}),160);});
 $('#sort').addEventListener('change',e=>changeState({sort:e.target.value}));
 $('#journal').addEventListener('change',e=>changeState({journal:e.target.value,source:''}));
 $('#field').addEventListener('change',e=>changeState({field:e.target.value}));
 $('#reset-filters').addEventListener('click',resetFilters);
 $('#load-more').addEventListener('click',()=>{visibleCount+=12;renderGallery({animate:true});});
 $('#export-shortlist').addEventListener('click',()=>{
  const recipes=entries.filter(e=>saved.has(e.id)).map(shownRecipe),picked=formats.filter(f=>saved.has(f.id)).map(shownFormat);
  download(shortlistMarkdown(recipes,references,picked,formats.map(shownFormat),structures.map(localizeStructure)),'visualization-shortlist.md');
  toast(t('exported',{n:recipes.length+picked.length}));
 });
 $('#close-dialog').addEventListener('click',()=>closeDetail());
 dialog.addEventListener('cancel',e=>{e.preventDefault();closeDetail();});
 dialog.addEventListener('click',e=>{if(e.target===dialog){const box=dialog.getBoundingClientRect();if(e.clientX<box.left||e.clientX>box.right||e.clientY<box.top||e.clientY>box.bottom)closeDetail();}});
 dialog.addEventListener('click',async e=>{if(e.target.closest('#copy-recipe-link')){
  const url=new URL(`?${current.type}=${current.id}#library`,location.href);
  keepLang(url);
  try{await navigator.clipboard.writeText(url.href);toast(t('link_copied'));}catch{toast(t('link_address'));}}});
 $('#reading-search')?.addEventListener('input',()=>{allReferences=false;renderReferences();});
 $('#more-references').addEventListener('click',()=>{allReferences=!allReferences;renderReferences();});
 document.addEventListener('keydown',e=>{if(e.key==='/'&&!dialog.open&&!['INPUT','TEXTAREA','SELECT'].includes(document.activeElement?.tagName)&&!e.metaKey&&!e.ctrlKey&&!e.altKey){e.preventDefault();$('#search').focus();}});
 window.addEventListener('popstate',()=>{clearTimeout(searchTimer);planner.restore();const item=readLocation();visibleCount=12;renderGallery();if(item)openItem(item,{history:false});else closeDetail({history:false});});
 const narrow=window.matchMedia('(max-width:700px)');$('#category-details').open=!narrow.matches;narrow.addEventListener('change',e=>{$('#category-details').open=!e.matches;});
}
function openItem(item,options){if(item.type==='format')openFormat(item.id,options);else openRecipe(item.id,options);}
async function initialize(){
 await initI18n();
 onLanguageChange(refreshLanguage);
 const specimen=$('#specimen');
 if(specimen)mountSpecimen(specimen,{reducedMotion:reducedMotion()});
 renderDecorations();
 initHeader();initScrollSpy();
 try{
  const[catalogue,refs,geography,library]=await Promise.all([readJSON('./data/catalogue.json'),readJSON('./data/references.json'),readJSON('./assets/world-path.json'),readJSON('./data/formats.json')]);
  if(!Array.isArray(catalogue.entries)||!Array.isArray(refs)||!Array.isArray(library.formats))throw new Error('The library data has an unexpected format.');
  entries=catalogue.entries;references=refs;formats=library.formats;structures=library.structures;fields=library.fields;setWorld(geography.paths);
  for(const item of [...entries,...formats])item.search=searchBlob(item);
  saved=loadSaved(storage,new Set([...entries.map(e=>e.id),...formats.map(f=>f.id)]));
  const cited=new Set(entries.flatMap(e=>e.references.map(r=>r.id)));
  journals=[...new Set(references.filter(r=>cited.has(r.id)).map(r=>r.journal))];
  $('#journal').innerHTML=`<option value="">${t('all_journals')}</option>`+journals.map(j=>`<option value="${esc(j)}">${esc(j)}</option>`).join('');
  planner=mountPlanner($('#planner'),formats,structures,{download,toast});
  const item=readLocation();
  wireEvents();renderGallery();renderReferences();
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
  $('#results-label').textContent=t('load_failed');
  $('#gallery').innerHTML=`<div class="load-error" role="alert"><h3>${t('load_failed_title')}</h3><p>${t('load_failed_lead')}</p></div>`;
 }
}
export const ready=initialize();
