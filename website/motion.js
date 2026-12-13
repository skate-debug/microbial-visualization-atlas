// Motion shared by the home page and the guide pages. Every effect honours the
// reduced-motion setting, and the page stays complete without JavaScript:
// content is only hidden for a reveal once this script is running.

export const reducedMotion = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches;

/** Sticky header (wider screens): it turns into a compact frosted bar once the page scrolls. */
export function initHeader() {
  const bar = document.querySelector('.header-bar');
  if (!bar) return;
  let queued = false;
  const update = () => { queued = false; bar.classList.toggle('is-scrolled', window.scrollY > 8); };
  window.addEventListener('scroll', () => { if (!queued) { queued = true; requestAnimationFrame(update); } }, {passive: true});
  update();
}

/** Mark the navigation link of the home-page section that crosses the middle of the screen. */
export function initScrollSpy() {
  if (!('IntersectionObserver' in window)) return;
  const links = [...document.querySelectorAll('.site-header nav a[href*="#"]')]
    .map(a => [a, document.getElementById(a.hash.slice(1))]).filter(([, section]) => section);
  const visible = new Set();
  const observer = new IntersectionObserver(entries => {
    entries.forEach(e => e.isIntersecting ? visible.add(e.target) : visible.delete(e.target));
    links.forEach(([a, section]) => a.classList.toggle('is-current', visible.has(section)));
  }, {rootMargin: '-45% 0px -54% 0px'});
  links.forEach(([, section]) => observer.observe(section));
}

/** Fade and lift [data-reveal] elements in as they enter the screen. */
export function initReveal(root = document) {
  const items = [...root.querySelectorAll('[data-reveal]:not(.is-revealed)')];
  if (!items.length) return;
  if (reducedMotion() || !('IntersectionObserver' in window)) { items.forEach(el => el.classList.add('is-revealed')); return; }
  const observer = new IntersectionObserver(entries => entries.forEach(e => {
    if (!e.isIntersecting) return;
    e.target.classList.add('is-revealed');
    observer.unobserve(e.target);
  }), {rootMargin: '0px 0px -8% 0px'});
  const fold = window.innerHeight * 0.92;
  for (const el of items) {
    if (el.getBoundingClientRect().top < fold) el.classList.add('is-revealed');   // already in view: never hidden
    else observer.observe(el);
  }
  document.documentElement.classList.add('reveal-ready');
}

/** Count [data-count] numbers up from zero the first time they are seen. */
export function initCounters(root = document) {
  if (reducedMotion() || !('IntersectionObserver' in window)) return;
  const observer = new IntersectionObserver(entries => entries.forEach(e => {
    if (!e.isIntersecting) return;
    observer.unobserve(e.target);
    countUp(e.target);
  }), {threshold: 0.6});
  root.querySelectorAll('[data-count]').forEach(el => observer.observe(el));
}
function countUp(el) {
  const target = Number(el.dataset.count);
  if (!Number.isFinite(target) || target <= 0) return;
  const start = performance.now(), duration = 900 + Math.min(target, 150) * 4;
  const frame = now => {
    const t = Math.min(1, (now - start) / duration);
    el.textContent = String(Math.round(target * (1 - (1 - t) ** 3)));
    if (t < 1) requestAnimationFrame(frame);
  };
  el.textContent = '0';
  requestAnimationFrame(frame);
}

/** Record where each keyed child sits, before the container is redrawn. */
export function snapshot(container, key) {
  if (reducedMotion() || !Element.prototype.animate) return null;
  return new Map([...container.children].map(el => [key(el), el.getBoundingClientRect()]).filter(([id]) => id));
}
/** After a redraw, slide kept children from their old places and fade new ones in. */
export function playFlip(container, before, key) {
  if (!before) return;
  let fresh = 0;
  for (const el of container.children) {
    const old = before.get(key(el)), now = el.getBoundingClientRect();
    if (old) {
      const dx = old.left - now.left, dy = old.top - now.top;
      if (Math.abs(dx) + Math.abs(dy) > 1) {
        el.animate([{transform: `translate(${dx}px, ${dy}px)`}, {transform: 'none'}], {duration: 520, easing: 'cubic-bezier(.2,.75,.25,1)'});
      }
    } else if (now.top < window.innerHeight + 120 && now.bottom > -120) {   // only what can be seen
      el.animate([{opacity: 0, transform: 'translateY(16px) scale(.985)'}, {opacity: 1, transform: 'none'}],
        {duration: 460, delay: Math.min(fresh++, 11) * 30, easing: 'cubic-bezier(.2,.75,.25,1)', fill: 'backwards'});
    }
  }
}

/** A short pop, for a control whose state just changed. */
export function pulse(el) {
  if (!reducedMotion() && el?.animate) el.animate([{transform: 'scale(1)'}, {transform: 'scale(1.22)'}, {transform: 'scale(1)'}], {duration: 320, easing: 'ease-out'});
}

/** Reading progress through an article, drawn by .read-progress. */
export function initProgress(article) {
  const bar = document.querySelector('.read-progress span');
  if (!bar || !article) return;
  let queued = false;
  const update = () => {
    queued = false;
    const box = article.getBoundingClientRect(), travel = box.height - window.innerHeight;
    const done = travel > 0 ? Math.min(1, Math.max(0, -box.top / travel)) : 1;
    bar.style.transform = `scaleX(${done.toFixed(4)})`;
  };
  const queue = () => { if (!queued) { queued = true; requestAnimationFrame(update); } };
  window.addEventListener('scroll', queue, {passive: true});
  window.addEventListener('resize', queue);
  update();
}
