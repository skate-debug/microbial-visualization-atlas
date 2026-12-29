// The editor is local to this page. No caption text enters URLs or browser storage.
import {escapeText as esc} from './previews.js';
import {t} from './i18n.js';

export function captionPrompts(format) {
  return [t('caption_shows'), ...format.caption];
}

export function captionText(format, answers) {
  const statements = captionPrompts(format).map((prompt, i) => {
    const sentence = (answers[i] || '').trim();
    if (!sentence) return '[' + prompt + ']';
    return /[.!?。！？]$/.test(sentence) ? sentence : sentence + '.';
  });
  return statements.join(' ');
}

const drafts = new Map();

export function mountCaption(root, format, {download, toast}) {
  const prompts = captionPrompts(format);
  const answers = drafts.get(format.id) || prompts.map(() => '');
  root.innerHTML = `<summary>${t('draft_caption')}</summary>
    <div class="caption-body">
      <p>${t('caption_intro')}</p>
      ${prompts.map((prompt, i) =>
        `<label>${esc(prompt)}<textarea rows="2" data-answer="${i}" autocomplete="off"></textarea></label>`).join('')}
      <div class="caption-heading"><strong>${t('caption_preview')}</strong><span role="status"></span></div>
      <p class="caption-preview" tabindex="0"></p>
      <div class="caption-actions">
        <button type="button" class="button button-primary" data-copy-caption>${t('caption_copy')}</button>
        <button type="button" class="text-button" data-export-caption>${t('caption_download')}</button>
      </div>
    </div>`;
  const preview = root.querySelector('.caption-preview');
  const status = root.querySelector('[role="status"]');
  function refresh() {
    preview.textContent = captionText(format, answers);
    const completed = answers.filter(answer => answer.trim()).length;
    const label = t('caption_filled', {done: completed, total: prompts.length});
    if (status.textContent !== label) status.textContent = label;
  }
  root.querySelectorAll('textarea').forEach((field, i) => {
    field.value = answers[i];
    field.addEventListener('input', () => {
      answers[i] = field.value;
      drafts.set(format.id, answers);
      refresh();
    });
  });
  root.querySelector('[data-export-caption]').addEventListener('click', () =>
    download(preview.textContent + '\n', format.id + '-caption.txt', 'text/plain;charset=utf-8'));
  root.querySelector('[data-copy-caption]').addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(preview.textContent);
      toast(answers.every(answer => answer.trim()) ? t('caption_copied') : t('caption_draft_copied'));
    } catch {
      preview.focus();
      const selection = window.getSelection();
      selection?.selectAllChildren(preview);
      toast(t('caption_select'));
    }
  });
  refresh();
}
