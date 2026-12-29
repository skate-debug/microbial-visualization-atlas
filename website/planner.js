import {SITE_URL} from './catalogue-core.js';
import {escapeText as esc} from './previews.js';
import {t, localizeFormat, localizeStructure, goalLabel, currentLang} from './i18n.js';

// Each goal identifies one format and an editorial comparison from its related
// formats. These are starting points, not statistical rankings.
export const goals = {
  histogram: ['Counts across intervals', 'ecdf'],
  'box-points': ['Medians and raw values', 'raincloud'],
  violin: ['Distribution shapes', 'box-points'],
  raincloud: ['Shape and individual values', 'violin'],
  ridgeline: ['Shifts across many groups', 'ecdf'],
  ecdf: ['Fraction below a threshold', 'histogram'],
  'qq-plot': ['Fit to a reference distribution', 'ecdf'],
  'dot-plot': ['Ranks across categories', 'interval-plot'],
  'interval-plot': ['Estimates and uncertainty', 'dot-plot'],
  'paired-slope': ['Within-subject changes', 'interval-plot'],
  'bland-altman': ['Agreement between methods', 'paired-slope'],
  'funnel-plot': ['Small-study effects', 'interval-plot'],
  volcano: ['Effect sizes and evidence', 'interval-plot'],
  'scatter-fit': ['Trend between two variables', 'hexbin'],
  hexbin: ['Density of overlapping points', 'scatter-fit'],
  'correlation-matrix': ['Pairwise correlations', 'scatter-fit'],
  'stacked-bars': ['Shares of a whole', 'ternary'],
  ternary: ['Trade-offs among three parts', 'stacked-bars'],
  dendrogram: ['Nested clusters', 'heatmap'],
  phylogeny: ['Shared ancestry and traits', 'dendrogram'],
  'node-link': ['Individual connections', 'chord'],
  chord: ['Links between groups', 'node-link'],
  sankey: ['Transfers between stages', 'chord'],
  'time-series': ['Trends and event timing', 'survival'],
  survival: ['Time to an event', 'ecdf'],
  'point-map': ['Sampling sites and effort', 'contour'],
  contour: ['A continuous surface', 'point-map'],
  'vector-field': ['Direction and magnitude', 'contour'],
  spectrum: ['Peaks across samples', 'spectrogram'],
  spectrogram: ['Frequency changes over time', 'spectrum'],
  bode: ['Gain and phase', 'spectrum'],
  'image-channels': ['Spatial overlap of channels', 'kymograph'],
  kymograph: ['Motion along a path', 'image-channels'],
  'genome-tracks': ['Gene order across genomes', 'manhattan'],
  manhattan: ['Associations along a genome', 'genome-tracks'],
  heatmap: ['Patterns in individual features', 'ordination'],
  ordination: ['Similarity between samples', 'heatmap'],
  'parallel-coordinates': ['Profiles across variables', 'heatmap'],
  upset: ['Exact set intersections', 'stacked-bars'],
  'roc-pr': ['Performance across thresholds', 'calibration'],
  calibration: ['Reliability of probabilities', 'roc-pr'],
  'confusion-matrix': ['Errors by predicted class', 'roc-pr'],
  workflow: ['Analysis steps and decisions', 'sankey']
};

export function planPair(formats, primary, comparison) {
  const find = id => formats.find(f => f.id === id);
  const a = find(primary) || find('ordination') || formats[0];
  const b = (comparison !== a.id && find(comparison)) || find(goals[a.id][1]);
  return [a, b];
}

export function planURL([a,b], base = SITE_URL) {
  return new URL(`?plan=${a.id}&compare=${b.id}#planner`, base).href;
}

export function planMarkdown(pair) {
  const lines = ['# Figure plan', '', `[Reopen this comparison](${planURL(pair)})`, '',
    'The previews use separate synthetic examples. Check which inputs your study supports.', '',
    '## Study notes', '', '- Research question', '- Independent sampling unit', '- Intended comparison',
    '- Chosen format and rationale', ''];
  for (const f of pair) {
    lines.push(`## ${f.name}`, '', f.question, '', f.use_when, '', '### Required inputs', '',
      f.data.unit + '.', ...f.data.columns.map(c => `- ${c.name} (${c.type}) — ${c.meaning}`),
      '', '### Interpretation', '', f.avoid_when, '', ...f.pitfalls.map(p => '- ' + p), '',
      '### Caption checklist', '', ...f.caption.map(c => '- [ ] ' + c), '',
      `[Open guide](${SITE_URL}?format=${f.id}#library) · [Download Python, R and data](${SITE_URL}downloads/formats/${f.id}.zip)`, '');
  }
  return lines.join('\n');
}

function panel(raw) {
  const f = localizeFormat(raw);
  const name = esc(f.name), id = esc(f.id);
  return `<article class="plan-option">
    <button class="plan-preview" type="button" data-open-format="${id}" aria-label="${esc(t('plan_inspect', {name: f.name}))}">
      <img src="./library/${id}/preview.svg" alt="${esc(t('plan_alt', {name: f.name}))}">
    </button>
    <div class="plan-description">
      <h3>${name}</h3>
      <p>${esc(f.use_when)}</p>
      <details><summary>${t('plan_inputs')}</summary><p>${esc(f.data.unit)}.</p><p>${esc(f.avoid_when)}</p></details>
      <div class="plan-actions"><button type="button" class="button button-outline" data-open-format="${id}" aria-label="${esc(t('plan_open_aria', {name: f.name}))}">${t('plan_open')}</button>
      <a class="text-button" href="./downloads/formats/${id}.zip" download aria-label="${esc(t('plan_zip_aria', {name: f.name}))}">${t('download_zip')}</a></div>
    </div>
  </article>`;
}

export function mountPlanner(root, formats, structures, {download, toast}) {
  const get = id => root.querySelector('#' + id);
  const shape = get('plan-structure'), goal = get('plan-goal'), compare = get('plan-compare');
  const options = (items, label = f => f.name) => items.map(f =>
    `<option value="${esc(f.id)}">${esc(label(f))}</option>`).join('');
  const byName = [...formats].sort((a,b) => localizeFormat(a).name.localeCompare(localizeFormat(b).name, currentLang()==='zh-CN'?'zh-CN':'en'));
  let pair;

  function draw(primary, comparison) {
    pair = planPair(formats, primary, comparison);
    const [a, b] = pair;
    shape.innerHTML = options(structures, s => localizeStructure(s).name);
    shape.value = a.structure;
    const choices = formats.filter(f => f.structure === a.structure);
    goal.innerHTML = options(choices, f => goalLabel(f.id, goals[f.id][0]));
    goal.value = a.id;
    goal.disabled = choices.length === 1;
    const related = byName.filter(f => a.related.includes(f.id));
    const rest = byName.filter(f => f !== a && !related.includes(f));
    compare.innerHTML = `<optgroup label="${t('plan_related')}">${options(related, f => localizeFormat(f).name)}</optgroup>
      <optgroup label="${t('plan_other')}">${options(rest, f => localizeFormat(f).name)}</optgroup>`;
    compare.value = b.id;
    for (const control of [shape,goal,compare]) {
      const display = control.nextElementSibling;
      if (display) display.textContent = control.selectedOptions[0].textContent;
    }
    get('plan-results').innerHTML = pair.map(panel).join('');
    get('plan-status').textContent = t('plan_comparing', {a: localizeFormat(a).name, b: localizeFormat(b).name});
  }
  function select(primary, comparison, {push=false}={}) {
    draw(primary, comparison);
    const url = new URL(location.href);
    url.searchParams.set('plan', pair[0].id);
    url.searchParams.set('compare', pair[1].id);
    if (currentLang()==='zh-CN') url.searchParams.set('lang','zh-CN');
    url.hash = 'planner';
    history[push ? 'pushState' : 'replaceState']({}, '', url);
  }
  function restore() {
    const params = new URLSearchParams(location.search);
    draw(params.get('plan'), params.get('compare'));
  }
  shape.addEventListener('change', () => select(formats.find(f => f.structure === shape.value).id));
  goal.addEventListener('change', () => select(goal.value));
  compare.addEventListener('change', () => select(goal.value, compare.value));
  get('plan-download').addEventListener('click', () =>
    download(planMarkdown(pair), `figure-plan-${pair[0].id}-${pair[1].id}.md`));
  get('plan-share').addEventListener('click', async () => {
    const url = planURL(pair, location.href);
    try {
      await navigator.clipboard.writeText(url);
      toast(t('plan_copied'));
    } catch {
      select(...pair.map(f => f.id));
      toast(t('plan_copy_bar'));
    }
  });
  restore();
  return {restore, select};
}
