// Guide pages: tickable final checklists (kept in this browser, copyable as
// Markdown), a contents list that marks the section in view, and a bar that
// shows how far through the guide the reader is.
import {initHeader, initProgress} from './motion.js';

initHeader();
initProgress(document.querySelector('.prose'));

(() => {
  const page = location.pathname.replace(/index\.html$/, '');
  let store = null;
  try { store = window.localStorage; } catch { /* checklists still work without storage */ }
  const toast = message => {
    const el = document.getElementById('toast');
    if (!el) return;
    el.textContent = message;
    el.classList.add('show');
    clearTimeout(toast.timer);
    toast.timer = setTimeout(() => el.classList.remove('show'), 2400);
  };

  document.querySelectorAll('ul.checklist').forEach((list, n) => {
    const key = `atlas-checklist:${page}:${n}`;
    let ticked = [];
    try { ticked = JSON.parse(store?.getItem(key) || '[]'); } catch { ticked = []; }
    const items = [...list.children];
    items.forEach((li, i) => {
      const box = document.createElement('input');
      box.type = 'checkbox';
      box.id = `check-${n}-${i}`;
      box.checked = ticked.includes(i);
      const label = document.createElement('label');
      label.htmlFor = box.id;
      label.append(...li.childNodes);
      li.append(box, label);
      box.addEventListener('change', () => {
        const now = items.map((_, j) => j).filter(j => document.getElementById(`check-${n}-${j}`).checked);
        try { store?.setItem(key, JSON.stringify(now)); } catch { /* not persisted */ }
      });
    });
    const tools = document.createElement('div');
    tools.className = 'checklist-tools';
    tools.innerHTML = '<button type="button" class="text-button" data-copy>Copy as Markdown <span aria-hidden="true">↗</span></button><button type="button" class="text-button" data-clear>Clear ticks</button>';
    list.after(tools);
    tools.querySelector('[data-copy]').addEventListener('click', async () => {
      const text = items.map((li, i) => `- [${document.getElementById(`check-${n}-${i}`).checked ? 'x' : ' '}] ${li.querySelector('label').textContent.trim()}`).join('\n');
      try { await navigator.clipboard.writeText(text); toast('Checklist copied.'); } catch { toast('Copying is blocked here; select the list instead.'); }
    });
    tools.querySelector('[data-clear]').addEventListener('click', () => {
      items.forEach((_, i) => { document.getElementById(`check-${n}-${i}`).checked = false; });
      try { store?.removeItem(key); } catch { /* nothing stored */ }
    });
  });

  const links = new Map([...document.querySelectorAll('.guide-toc a[href^="#"]')].map(a => [a.getAttribute('href').slice(1), a]));
  if ('IntersectionObserver' in window && links.size) {
    const observer = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (!entry.isIntersecting) return;
        links.forEach(a => a.removeAttribute('aria-current'));
        links.get(entry.target.id)?.setAttribute('aria-current', 'location');
      });
    }, { rootMargin: '0px 0px -75% 0px' });
    links.forEach((_, id) => { const target = document.getElementById(id); if (target) observer.observe(target); });
  }
})();
