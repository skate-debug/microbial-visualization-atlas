// Language for the public site. English stays in the HTML and data files.
// Simplified Chinese overlays live in data/i18n.zh-CN.json and i18n/zh-CN/.
// Choice order matches the Earth & Ocean Evidence Atlas: ?lang=, then storage,
// then the browser language. The switch is in the header on every page.

export const LANGUAGES = ['en', 'zh-CN'];
export const STORAGE_KEY = 'atlas-language';

let language = 'en';
let pack = null;
const listeners = new Set();

export const currentLang = () => language;
export const isZh = () => language === 'zh-CN';

export function detectLanguage(search = '', stored = '', nav = '') {
  const query = new URLSearchParams(search.startsWith('?') ? search.slice(1) : search).get('lang');
  if (LANGUAGES.includes(query)) return query;
  if (LANGUAGES.includes(stored)) return stored;
  return String(nav).toLowerCase().startsWith('zh') ? 'zh-CN' : 'en';
}

function readStored() {
  try { return window.localStorage.getItem(STORAGE_KEY) || ''; } catch { return ''; }
}

function writeStored(value) {
  try { window.localStorage.setItem(STORAGE_KEY, value); } catch { /* language still applies for this page */ }
}

export function t(key, vars = {}) {
  const table = language === 'zh-CN' ? pack?.ui : null;
  let text = (table && table[key]) || UI_EN[key] || key;
  for (const [name, value] of Object.entries(vars)) text = text.replaceAll(`{${name}}`, String(value));
  return text;
}

export function ui(key) {
  return t(key);
}

function varsFrom(el) {
  return {
    formats: el.dataset.formats || '',
    recipes: el.dataset.recipes || '',
    references: el.dataset.references || el.dataset.referencesCount || '',
    edition: el.dataset.edition || '',
    n: el.dataset.n || ''
  };
}

function applyNode(el) {
  const vars = varsFrom(el);
  if (el.dataset.i18n) el.textContent = t(el.dataset.i18n, vars);
  if (el.dataset.i18nHtml) el.innerHTML = t(el.dataset.i18nHtml, vars);
  if (el.dataset.i18nPlaceholder) el.setAttribute('placeholder', t(el.dataset.i18nPlaceholder, vars));
  if (el.dataset.i18nAria) el.setAttribute('aria-label', t(el.dataset.i18nAria, vars));
  if (el.dataset.i18nTitle) el.setAttribute('title', t(el.dataset.i18nTitle, vars));
}

export function applyStatic(root = document) {
  root.querySelectorAll('[data-i18n],[data-i18n-html],[data-i18n-placeholder],[data-i18n-aria],[data-i18n-title]').forEach(applyNode);
  const title = document.querySelector('title');
  if (title?.dataset.i18n) document.title = t(title.dataset.i18n);
  if (title?.dataset.titleEn) document.title = language === 'zh-CN' ? title.dataset.titleZh : title.dataset.titleEn;
  const description = document.querySelector('meta[name="description"]');
  if (description?.dataset.i18n) description.setAttribute('content', t(description.dataset.i18n, varsFrom(description)));
  document.querySelectorAll('[data-language-choice]').forEach(button => {
    const on = button.dataset.languageChoice === language;
    button.setAttribute('aria-pressed', String(on));
  });
  document.querySelectorAll('[data-lang-block]').forEach(block => {
    block.hidden = block.dataset.langBlock !== language;
  });
  const heading = document.getElementById('guide-title');
  if (heading?.dataset.headingEn) heading.textContent = language === 'zh-CN' ? heading.dataset.headingZh : heading.dataset.headingEn;
  const lead = document.querySelector('.guide-lead');
  if (lead?.dataset.leadEn) lead.textContent = language === 'zh-CN' ? lead.dataset.leadZh : lead.dataset.leadEn;
  document.documentElement.lang = language;
  document.documentElement.dataset.language = language;
  document.documentElement.classList.add('i18n-ready');
}

function countsFrom(el) {
  return {
    formats: el.dataset.formats || '',
    recipes: el.dataset.recipes || '',
    references: el.dataset.references || ''
  };
}

export function localizeFormat(format) {
  const zh = pack?.formats?.[format.id];
  if (!zh || language !== 'zh-CN') return format;
  return {
    ...format,
    name: zh.name || format.name,
    aka: zh.aka || format.aka,
    question: zh.question || format.question,
    summary: zh.summary || format.summary,
    use_when: zh.use_when || format.use_when,
    avoid_when: zh.avoid_when || format.avoid_when,
    pitfalls: zh.pitfalls || format.pitfalls,
    caption: zh.caption || format.caption,
    data: {
      ...format.data,
      unit: zh.unit || format.data.unit,
      columns: format.data.columns.map(column => ({
        ...column,
        meaning: zh.columns?.[column.name] || column.meaning
      }))
    }
  };
}

export function localizeRecipe(entry) {
  const zh = pack?.recipes?.[entry.id];
  if (!zh || language !== 'zh-CN') return entry;
  return { ...entry, ...zh };
}

export function localizeStructure(structure) {
  const zh = pack?.structures?.[structure.id];
  if (!zh || language !== 'zh-CN') return structure;
  return { ...structure, ...zh };
}

export function localizeField(field) {
  const zh = pack?.fields?.[field.id];
  if (!zh || language !== 'zh-CN') return field;
  return { ...field, name: zh.name || field.name };
}

export function localizeReference(reference) {
  const zh = pack?.references?.[reference.id];
  if (!zh || language !== 'zh-CN') return reference;
  return { ...reference, ...zh };
}

export function categoryLabel(prefix, fallback) {
  if (language === 'zh-CN' && pack?.categories?.[prefix]) return pack.categories[prefix];
  return fallback;
}

export function evidenceLabel(status, fallback) {
  if (language === 'zh-CN' && pack?.evidence?.[status]) return pack.evidence[status];
  return fallback;
}

export function collectionText(id, fallback) {
  if (language === 'zh-CN' && pack?.collections?.[id]) return pack.collections[id];
  return fallback;
}

export function goalLabel(formatId, fallback) {
  if (language === 'zh-CN' && pack?.goals?.[formatId]) return pack.goals[formatId];
  return fallback;
}

export function familyLabel(family) {
  if (language === 'zh-CN' && pack?.families?.[family]) return pack.families[family];
  return family;
}

export function searchBlob(item) {
  if (!pack) return '';
  if (item.question && pack.formats?.[item.id]) {
    const zh = pack.formats[item.id];
    return [zh.name, ...(zh.aka || []), zh.question, zh.summary, zh.use_when, zh.avoid_when, zh.unit, ...(zh.pitfalls || []), ...Object.values(zh.columns || {})].join(' ');
  }
  if (pack.recipes?.[item.id]) {
    const zh = pack.recipes[item.id];
    return [zh.name, zh.family, zh.question, zh.minimum_data, zh.design_tip, zh.interpretation_limit].join(' ');
  }
  return '';
}

export function onLanguageChange(fn) {
  listeners.add(fn);
  return () => listeners.delete(fn);
}

function setUrl(next) {
  const url = new URL(location.href);
  if (next === 'en') url.searchParams.delete('lang');
  else url.searchParams.set('lang', next);
  history.replaceState({}, '', url);
}

export async function setLanguage(next, { persist = true } = {}) {
  if (!LANGUAGES.includes(next) || next === language) {
    applyStatic();
    return language;
  }
  language = next;
  if (persist) writeStored(next);
  setUrl(next);
  if (next === 'zh-CN' && !pack) await loadPack();
  applyStatic();
  preserveLangLinks();
  listeners.forEach(fn => fn(language));
  return language;
}

async function loadPack() {
  const prefix = document.documentElement.dataset.root || './';
  const version = new URL(import.meta.url).search;
  const response = await fetch(`${prefix}data/i18n.zh-CN.json${version}`);
  if (!response.ok) throw new Error(`Could not load Chinese translations (${response.status})`);
  pack = await response.json();
}

export function withLang(href) {
  try {
    const url = new URL(href, location.href);
    if (url.origin !== location.origin) return href;
    if (language === 'zh-CN') url.searchParams.set('lang', 'zh-CN');
    else url.searchParams.delete('lang');
    return url.pathname + url.search + url.hash;
  } catch {
    return href;
  }
}

export function preserveLangLinks(root = document) {
  root.querySelectorAll('a[href]').forEach(link => {
    const href = link.getAttribute('href');
    if (!href || href.startsWith('mailto:') || link.hasAttribute('download')) return;
    link.setAttribute('href', withLang(href));
  });
}

export async function initI18n() {
  language = detectLanguage(location.search, readStored(), navigator.language);
  if (new URLSearchParams(location.search).get('lang') === language) writeStored(language);
  try { await loadPack(); }
  catch (error) {
    console.error(error);
    if (language === 'zh-CN') language = 'en';
  }
  applyStatic();
  preserveLangLinks();
  document.querySelectorAll('[data-language-choice]').forEach(button => {
    button.addEventListener('click', () => setLanguage(button.dataset.languageChoice));
  });
  return language;
}

// English UI strings used when a key is missing from a translation pack,
// and as the source copy for tests.
export const UI_EN = {
  skip_library: 'Skip to the library',
  skip_guide: 'Skip to the guide',
  brand_home: 'Research Visualization Atlas home',
  brand: 'Research',
  brand_sub: 'Visualization Atlas',
  edition: 'Edition 03',
  footer_code: 'Code',
  footer_content: 'text and data',
  footer_maps: 'Map outlines:',
  nav_planner: 'Planner',
  nav_library: 'Library',
  nav_assess: 'Assess',
  nav_visualize: 'Visualize',
  nav_write: 'Write',
  nav_reading: 'Reading room',
  language: 'Language',
  hero_kicker: 'Edition 03',
  hero_title: 'Research Visualization Atlas',
  hero_lead: 'A catalogue of {formats} figure formats with Python and R templates, {recipes} biology recipes, and three guides from the research question to the written claim.',
  hero_plan: 'Open the planner',
  hero_library: 'Browse the library',
  hero_note: 'Open source. Example data are synthetic.',
  specimen_label: 'Synthetic example · cell length in soil and water',
  facts_formats: 'formats with Python and R templates',
  facts_recipes: 'biology recipes',
  facts_guides: 'research guides',
  facts_sources: 'sources',
  facts_access: 'Open access',
  planner_kicker: 'Planner',
  planner_title: 'Figure planner',
  planner_lead: 'Choose a data structure and compare two formats. Each preview uses its own synthetic example.',
  planner_structure: 'Data structure',
  planner_goal: 'What should readers see?',
  planner_compare: 'Compare with',
  planner_download: 'Download plan',
  planner_share: 'Copy link',
  planner_note: 'The Markdown file records both sets of inputs, interpretation notes and caption checklists.',
  library_kicker: 'Library',
  library_title: 'Format library and biology recipes',
  library_lead: 'Browse templates by data structure, or recipes by journal, theme and evidence.',
  view_formats: 'Formats',
  view_formats_note: 'Python and R templates',
  view_recipes: 'Biology recipes',
  view_recipes_note: 'Examples and their sources',
  search_library: 'Search the library',
  search_formats: 'Search formats',
  search_recipes: 'Search recipes',
  export_shortlist: 'Export shortlist',
  library_categories: 'Library categories',
  structures: 'Data structures',
  themes: 'Research themes',
  download_formats: 'Download all formats',
  download_recipes: 'Download all recipes',
  all_fields: 'All fields',
  field: 'Field',
  journal: 'Source journal',
  all_journals: 'All journals',
  sort: 'Sort',
  loading: 'Loading the library…',
  reset_filters: 'Reset filters',
  library_items: 'Library items',
  empty_title: 'No entries in this view.',
  empty_lead: 'Try a broader search or reset the filters.',
  empty_all: 'Show everything',
  show_more: 'Show more',
  gallery_formats: 'Format previews are drawn by each Python template from synthetic example data.',
  gallery_recipes: 'Recipe previews are illustrations with synthetic values. Open a recipe for data requirements, references and the formats it uses.',
  guides_kicker: 'Guides',
  guides_title: 'Assessment, visualization and writing',
  guides_lead: 'Each guide is a procedure for the paper. The same text can be installed as a skill for an assistant that reads SKILL.md.',
  guides_note: 'Each guide downloads as a skill folder for Claude Code (~/.claude/skills/) or any assistant that reads SKILL.md files. The visualization skill consults this library\'s format index before it draws.',
  collections_kicker: 'Biology',
  collections_title: 'Starting sets',
  collections_lead: 'Three groups of eight recipes, arranged by the question they help answer.',
  collection_communities: 'Communities and place',
  collection_communities_lead: 'Composition, diversity, geography and the environmental gradients that accompany them.',
  collection_communities_go: 'Open these recipes',
  collection_genomes: 'Genomes',
  collection_genomes_lead: 'Evolutionary relationships, genome organization and functional potential.',
  collection_genomes_go: 'Open these recipes',
  collection_connections: 'Connections',
  collection_connections_lead: 'Ecological associations, metabolic processes, space and time.',
  collection_connections_go: 'Open these recipes',
  recipes_count_8: '8 recipes',
  reading_kicker: 'Sources',
  reading_title: 'Reading room',
  reading_lead: 'Study figures and method papers cited by the atlas, with figure locations and how far each source was checked.',
  search_sources: 'Search sources',
  search_sources_ph: 'Author, journal, topic or DOI',
  refs_all: 'All {references}',
  refs_studies: 'Study papers',
  refs_methods: 'Methods and design',
  download_reading: 'Download the reading list',
  show_all_refs: 'Show all references',
  about_kicker: 'Notes',
  about_title: 'Evidence labels',
  about_lead: 'Every format ships with templates that are run and checked on each change. Every biology recipe records how far the cited evidence goes.',
  about_guide: 'Download the design notes',
  evidence_tested: 'Tested formats',
  evidence_tested_lead: 'Each template runs in Python and R in the project checks, and its 600-dpi export is verified against its stated size.',
  evidence_direct: 'Verified examples',
  evidence_direct_lead: 'The encoding appears in a cited figure or original method. Suggested applications may extend the example.',
  evidence_adapt: 'Adaptations',
  evidence_adapt_lead: 'Recipes inspired by related published work, with the proposed extension stated.',
  evidence_proposal: 'Further possibilities',
  evidence_proposal_lead: 'Additional formats to consider when the data and question support them.',
  footer_blurb: 'Figure formats with runnable templates, and guides for the question, figures and claims of a research paper.',
  footer_github: 'View the project on GitHub',
  footer_templates: 'Browse the templates',
  footer_formats: 'Download format data',
  footer_recipes: 'Download recipe data',
  footer_edition: 'Independent, literature-informed resource',
  footer_synthetic: 'Previews use synthetic data, not study results.',
  footer_licence: 'Code MIT · text and data CC BY 4.0',
  close: 'Close',
  noscript: 'The interactive library needs JavaScript. You can still browse the templates on GitHub, read the recipe catalogue or download the format data.',
  guide_download: 'Download as an AI skill',
  guide_source: 'Source on GitHub',
  guide_use: 'How to use this guide',
  guide_read: 'Read it here',
  guide_read_lead: 'Work through the sections in order, or jump from the contents. The final checklist can be ticked and copied.',
  guide_skill: 'Install it as a skill',
  guide_skill_lead: 'Unzip the download into ~/.claude/skills/ for Claude Code, or the skills folder of any assistant that reads SKILL.md files. Keep the folder whole so its references resolve.',
  guide_other: 'Other guides',
  guide_toc: 'On this page',
  guide_library: 'The format library',
  copy_markdown: 'Copy as Markdown',
  clear_ticks: 'Clear ticks',
  checklist_copied: 'Checklist copied.',
  copy_blocked: 'Copying is blocked here; select the list instead.',
  quick_all_formats: 'All formats',
  quick_all_recipes: 'All recipes',
  quick_starter: 'Start here',
  quick_direct: 'Verified examples',
  quick_saved: 'Shortlist',
  sort_library: 'Library order',
  sort_curated: 'Curated order',
  sort_az: 'Name A–Z',
  sort_id: 'Catalogue ID',
  all_structures: 'All data structures',
  all_themes: 'All research themes',
  json_formats: 'JSON · {n} formats',
  json_recipes: 'JSON · {n} recipes',
  showing: 'Showing {shown} of {total} {noun}{scope}',
  none_found: '0 {noun} found',
  noun_formats: 'formats',
  noun_recipes: 'recipes',
  show_n_more: 'Show {n} more {noun}',
  empty_saved: 'Save formats or recipes with the bookmark on any card. The shortlist stays in this browser.',
  empty_switch: 'Switch to {view} to see your saved items.',
  empty_broader: 'Try a broader search, another category, or reset the filters.',
  save_item: 'Save {name} to shortlist',
  remove_item: 'Remove {name} from shortlist',
  explore_item: 'Explore {name}',
  starter: 'Starter',
  specialist: 'Specialist',
  python_r: 'Python · R',
  saved_toast: 'Saved to your shortlist.',
  saved_tab: 'Saved for this tab. Browser storage is unavailable.',
  removed_toast: 'Removed from your shortlist.',
  exported: 'Exported {n} saved items.',
  missing_recipe: 'That recipe could not be found.',
  missing_format: 'That format could not be found.',
  recipe_kicker: 'Recipe {id} / {family}',
  format_kicker: 'Format / {structure}',
  synthetic_recipe: 'Illustration with synthetic values. See the linked paper for the original data and findings.',
  what_you_need: 'What you need',
  make_it_clear: 'Make it clear',
  read_carefully: 'Read it carefully',
  built_from: 'Built from formats',
  built_from_note: 'Each format has a runnable Python and R template to start from.',
  follow_evidence: 'Follow the evidence',
  no_example: 'This is an additional project proposal. No inspected journal example is claimed.',
  save_shortlist: 'Save to shortlist',
  saved_shortlist: 'Saved to shortlist',
  recipe_md: 'Recipe.md',
  copy_link: 'Copy link',
  enlarge: 'Enlarge {name}',
  format_alt: '{name}, drawn by its Python template from synthetic example data',
  common_in: 'Common in: {fields}',
  synthetic_size: 'Synthetic example · {w} × {h} mm',
  enlarge_preview: 'Enlarge preview',
  templates_python_r: 'Python and R templates',
  download_zip: 'Download ZIP',
  compare_formats: 'Compare formats',
  draft_caption: 'Draft a caption',
  zip_contents: 'Python, R, example data, preview and setup guide',
  use_when: 'Use it when',
  avoid_when: 'Avoid it when',
  your_data: 'Your data',
  col_name: 'Column or file',
  col_type: 'Type',
  col_meaning: 'Meaning',
  say_caption: 'Say in the caption',
  templates: 'Templates',
  run_templates: 'Run python plot.py (needs {python}) or Rscript plot.R (needs {r}) inside the folder. Replace the example files with your own tables in the same shape.',
  show_code: 'Show template code',
  show_python: 'Show Python',
  show_r: 'Show R',
  copy_code: 'Copy code',
  loading_code: 'Loading…',
  code_failed: 'The code could not be loaded here. Download the file above or open the folder on GitHub.',
  applied_biology: 'Applied in biology',
  related_formats: 'Related formats',
  sources: 'Sources',
  no_method_source: 'No single method source is cited for this general form. The pitfalls and caption checks above carry its guidance.',
  guide_md: 'Guide.md',
  folder_github: 'Folder on GitHub',
  code_copied: 'Code copied.',
  copy_code_manual: 'Select the code and copy it manually.',
  copy_code_select: 'Select the code to copy it.',
  link_copied: 'Link copied.',
  link_address: 'The shareable link is in your address bar.',
  sources_n: '{n} sources',
  source_n: '{n} source',
  no_sources: 'No matching sources. Try a shorter search or choose All.',
  method_checks: 'Method and checks',
  figures_explore: 'Figures to explore',
  checked: 'Checked: {text}',
  open_article: 'Open article or manuscript',
  show_fewer_refs: 'Show fewer references',
  show_n_refs: 'Show all {n} references',
  citing: '{kind} citing {authors} ({year}) · {title}',
  explore_n: 'Explore {n} {noun}',
  load_failed: 'The interactive library could not load.',
  load_failed_title: 'The library did not load.',
  load_failed_lead: 'Refresh this page, or read the recipe catalogue. All formats are also available as downloadable JSON, with templates on GitHub.',
  plan_related: 'Related formats',
  plan_other: 'Other formats',
  plan_inspect: 'Inspect {name}',
  plan_alt: '{name} with synthetic example data',
  plan_inputs: 'Inputs and limits',
  plan_open: 'Open guide',
  plan_open_aria: 'Open guide for {name}',
  plan_zip_aria: 'Download {name} ZIP',
  plan_comparing: 'Comparing {a} and {b}.',
  plan_copied: 'Comparison link copied.',
  plan_copy_bar: 'Copy the comparison link from the address bar.',
  caption_intro: 'Write a sentence for each prompt. Blank answers stay in brackets. Download the draft before you leave or reload the page.',
  caption_preview: 'Caption preview',
  caption_copy: 'Copy caption',
  caption_download: 'Download .txt',
  caption_filled: '{done} of {total} prompts filled',
  caption_copied: 'Caption copied.',
  caption_draft_copied: 'Draft copied with prompts in brackets.',
  caption_select: 'Copy the selected caption text.',
  caption_shows: 'What the figure shows',
  specimen_kicker: 'One dataset, five formats',
  specimen_aria: 'One synthetic dataset, redrawn as five formats from the library',
  specimen_pause: 'Pause',
  specimen_play: 'Play',
  specimen_pause_aria: 'Pause the animation',
  specimen_play_aria: 'Play the animation',
  specimen_steps: 'Show the same data as',
  specimen_explore: 'Open format',
  specimen_note: 'Synthetic data · 40 isolates per habitat',
  specimen_csv: 'Download CSV',
  specimen_soil: 'Soil',
  specimen_water: 'Water',
  specimen_axis: 'Cell length (µm)',
  specimen_ecdf: 'Cumulative proportion',
  specimen_peaks: 'two peaks',
  specimen_title: 'Cell length of 40 isolates from soil and 40 from water, synthetic data',
  specimen_box: 'Box plot with observations',
  specimen_box_step: 'Box',
  specimen_box_text: 'The box spans the middle 50% of each group. Each dot represents one isolate.',
  specimen_histogram: 'Histogram',
  specimen_histogram_text: 'At a bin width of 0.14 µm, the water samples form two clusters.',
  specimen_violin: 'Violin plot',
  specimen_violin_step: 'Violin',
  specimen_violin_text: 'Width shows estimated density. Smoothing affects how clearly the two water peaks appear.',
  specimen_ecdf_name: 'Cumulative distribution',
  specimen_ecdf_step: 'ECDF',
  specimen_ecdf_text: 'At any length, read the fraction of isolates at or below that value.',
  specimen_raincloud: 'Raincloud plot',
  specimen_raincloud_step: 'Raincloud',
  specimen_raincloud_text: 'The density shows two clusters in water. The points show the gap between them.',
  fallback_preview: 'A raincloud plot drawn by the library\'s Python template from synthetic data',
  page_title: 'Research Visualization Atlas · Figure formats, templates and research guides',
  page_description: '{formats} scientific figure formats with runnable Python and R templates, {recipes} biology recipes, and three guides for assessing a research question, designing figures and writing the paper.',
  guide_assess: 'Academic assessment',
  guide_visualize: 'Research visualization',
  guide_write: 'Scientific writing',
  guide_read_assess: 'Read the academic assessment guide',
  guide_read_visualize: 'Read the research visualization guide',
  guide_read_write: 'Read the scientific writing guide'
};
