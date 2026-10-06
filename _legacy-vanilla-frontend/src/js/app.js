/* ============================================================
   DELMX — application shell
   Theme, navigation, motion, and the shared interaction layer.
   ============================================================ */
import { $, $$, store, session, content, el, esc } from './store.js';

const root = document.documentElement;
const RMQ = matchMedia('(prefers-reduced-motion: reduce)');
const safe = {
  get(k) { try { return localStorage.getItem(k); } catch (_) { return null; } },
  set(k, v) { try { localStorage.setItem(k, v); } catch (_) {} },
};

/* ---------- session gate ----------
   Pages inside the product carry data-private. Without a session the
   visitor is sent to sign in, and back to where they were headed.   */
if (document.body.hasAttribute('data-private') && !session.isIn()) {
  const next = location.pathname.split('/').pop() + location.search;
  location.replace(`login.html?next=${encodeURIComponent(next)}`);
}

/* ---------- toasts ---------- */
const ICONS = {
  ok: 'fa-solid fa-circle-check',
  info: 'fa-solid fa-circle-info',
};
export function toast(message, kind = 'ok') {
  const host = $('#toasts');
  if (!host) return;
  const t = document.createElement('div');
  t.className = 'toast';
  t.innerHTML = `<i class="${ICONS[kind] || ICONS.ok} ic" aria-hidden="true"></i><span></span>`;
  t.lastChild.textContent = message;
  host.append(t);
  setTimeout(() => { t.classList.add('out'); setTimeout(() => t.remove(), 300); }, 2800);
}

/* ---------- theme ---------- */
function setTheme(theme, animate) {
  if (animate && !RMQ.matches) {
    root.classList.add('theming');
    setTimeout(() => root.classList.remove('theming'), 420);
  }
  root.dataset.theme = theme;
  const meta = $('meta[name="theme-color"]');
  if (meta) meta.content = theme === 'light' ? '#F6F6F7' : '#0A0A0B';
  const btn = $('#theme-btn');
  if (btn) {
    btn.setAttribute('aria-pressed', String(theme === 'light'));
    btn.setAttribute('aria-label', theme === 'light' ? 'Switch to dark mode' : 'Switch to light mode');
  }
  document.dispatchEvent(new CustomEvent('delmx:theme', { detail: theme }));
}
setTheme(root.dataset.theme === 'light' ? 'light' : 'dark', false);
$('#theme-btn')?.addEventListener('click', () => {
  const next = root.dataset.theme === 'light' ? 'dark' : 'light';
  setTheme(next, true);
  safe.set('delmx.theme', next);
});

/* ---------- sidebar: drawer + active indicator ---------- */
const sidebar = $('#sidebar');
const overlay = $('#sb-overlay');
const menuBtn = $('#menu-btn');
const mainArea = $('#main');
const DRAWER = matchMedia('(max-width: 720px)');
let lastFocused = null;

function openNav() {
  if (!DRAWER.matches || !sidebar) return;
  lastFocused = document.activeElement;
  sidebar.removeAttribute('inert');
  sidebar.classList.add('open');
  overlay?.classList.add('open');
  menuBtn?.setAttribute('aria-expanded', 'true');
  mainArea?.setAttribute('inert', '');
  $('.nav-link', sidebar)?.focus({ preventScroll: true });
}
function closeNav(restore = true) {
  if (!sidebar) return;
  sidebar.classList.remove('open');
  overlay?.classList.remove('open');
  menuBtn?.setAttribute('aria-expanded', 'false');
  mainArea?.removeAttribute('inert');
  if (DRAWER.matches) sidebar.setAttribute('inert', '');
  if (restore && lastFocused) lastFocused.focus({ preventScroll: true });
}
function syncDrawer() {
  if (!sidebar) return;
  if (DRAWER.matches) { if (!sidebar.classList.contains('open')) sidebar.setAttribute('inert', ''); }
  else { sidebar.removeAttribute('inert'); closeNav(false); }
}
menuBtn?.addEventListener('click', openNav);
$('#sb-close')?.addEventListener('click', () => closeNav());
overlay?.addEventListener('click', () => closeNav());
DRAWER.addEventListener('change', syncDrawer);
syncDrawer();

document.addEventListener('keydown', e => {
  if (e.key === 'Escape' && sidebar?.classList.contains('open')) closeNav();
  if (e.key === 'Tab' && sidebar?.classList.contains('open')) {
    const f = $$('a,button', sidebar).filter(n => n.offsetParent !== null);
    if (!f.length) return;
    const first = f[0], last = f[f.length - 1];
    if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
  }
});

/* active nav marker follows the current page link */
const navDot = $('.nav-dot');
function placeDot() {
  const active = $('.nav-link[aria-current="page"]');
  const nav = $('.sb-nav');
  if (!active || !nav || !navDot) return;
  const y = active.offsetTop + (active.offsetHeight - 20) / 2;
  navDot.style.setProperty('--y', `${y}px`);
  navDot.style.setProperty('--o', '1');
}
placeDot();
addEventListener('resize', placeDot);
document.fonts?.ready.then(placeDot);

/* ---------- scroll: topbar progress + reading line ---------- */
const progress = $('.progress-line');
const readLine = $('.read-line');
let ticking = false;
function onScroll() {
  if (ticking) return;
  ticking = true;
  requestAnimationFrame(() => {
    ticking = false;
    const max = root.scrollHeight - innerHeight;
    const p = max > 0 ? Math.min(1, Math.max(0, scrollY / max)) : 0;
    progress?.style.setProperty('--p', p.toFixed(4));
    if (readLine) {
      const art = $('.lesson-main');
      if (art) {
        const top = art.offsetTop, h = art.offsetHeight - innerHeight * 0.65;
        const v = h > 0 ? Math.min(1, Math.max(0, (scrollY - top) / h)) : 0;
        readLine.style.setProperty('--p', v.toFixed(4));
      }
    }
  });
}
addEventListener('scroll', onScroll, { passive: true });
onScroll();

/* ---------- reveal on scroll ---------- */
const io = new IntersectionObserver(entries => {
  entries.forEach(e => {
    if (!e.isIntersecting) return;
    const n = e.target;
    n.classList.add('in');
    io.unobserve(n);
    setTimeout(() => n.classList.add('done'), n.children.length * 60 + 800);
  });
}, { threshold: 0.12, rootMargin: '0px 0px -5% 0px' });
export function observeReveals(scope = document) {
  $$('.reveal', scope).forEach(n => {
    Array.from(n.children).forEach((c, i) => c.style.setProperty('--i', i));
    io.observe(n);
  });
}
observeReveals();

/* pause looping work in hidden tabs */
document.addEventListener('visibilitychange', () => document.body.classList.toggle('paused', document.hidden));

/* ---------- copy buttons ---------- */
document.addEventListener('click', async e => {
  const btn = e.target.closest('.code-copy');
  if (!btn) return;
  const pre = btn.closest('.code')?.querySelector('pre');
  const text = pre ? pre.innerText.replace(/\n$/, '') : '';
  let ok = false;
  try { await navigator.clipboard.writeText(text); ok = true; } catch (_) {
    try {
      const ta = document.createElement('textarea');
      ta.value = text; ta.style.position = 'fixed'; ta.style.opacity = '0';
      document.body.append(ta); ta.select(); ok = document.execCommand('copy'); ta.remove();
    } catch (_) {}
  }
  const label = btn.querySelector('.lbl');
  if (ok) {
    btn.classList.add('done');
    if (label) label.textContent = 'Copied';
    toast('Copied to clipboard');
    setTimeout(() => { btn.classList.remove('done'); if (label) label.textContent = 'Copy'; }, 1800);
  } else {
    toast('Copy is blocked here. Select the code instead.', 'info');
  }
});

/* ---------- tabs ---------- */
export function initTabs(scope = document) {
  $$('[data-tabs]', scope).forEach(group => {
    const buttons = $$('[role="tab"]', group);
    buttons.forEach(btn => {
      btn.addEventListener('click', () => select(btn));
      btn.addEventListener('keydown', e => {
        const i = buttons.indexOf(btn);
        if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') {
          e.preventDefault();
          const next = buttons[(i + (e.key === 'ArrowRight' ? 1 : buttons.length - 1)) % buttons.length];
          next.focus(); select(next);
        }
      });
    });
    function select(btn) {
      buttons.forEach(b => {
        const on = b === btn;
        b.setAttribute('aria-selected', String(on));
        b.tabIndex = on ? 0 : -1;
        const panel = document.getElementById(b.getAttribute('aria-controls'));
        if (panel) panel.hidden = !on;
      });
    }
    /* a link may point straight at a tab, e.g. profile.html#achievements */
    const wanted = location.hash.slice(1);
    if (wanted) {
      const target = buttons.find(b => b.id === `tab-${wanted}` || b.getAttribute('aria-controls') === `panel-${wanted}`);
      if (target) select(target);
    }
  });
}
initTabs();

/* ---------- user menu ---------- */
const userBtn = $('#user-btn');
const userMenu = $('#user-menu');
if (userBtn && userMenu) {
  const close = () => { userMenu.hidden = true; userBtn.setAttribute('aria-expanded', 'false'); };
  userBtn.addEventListener('click', e => {
    e.stopPropagation();
    const open = userMenu.hidden;
    userMenu.hidden = !open;
    userBtn.setAttribute('aria-expanded', String(open));
  });
  document.addEventListener('click', e => { if (!userMenu.contains(e.target)) close(); });
  document.addEventListener('keydown', e => { if (e.key === 'Escape') close(); });
}

/* ---------- global search ---------- */
const searchInput = $('#global-search');
const searchPanel = $('#search-results');
if (searchInput && searchPanel) {
  const ICON = {
    page: 'fa-solid fa-file-lines',
    course: 'fa-solid fa-layer-group',
    lesson: 'fa-solid fa-book-open',
    quiz: 'fa-solid fa-circle-question',
  };
  const svg = k => `<i class="${ICON[k] || ICON.page} ic" aria-hidden="true"></i>`;
  const PAGES = [
    ['Path', 'path.html'], ['Courses', 'courses.html'], ['Quizzes', 'quizzes.html'],
    ['Assessments', 'assessments.html'], ['Community overview', 'overview.html'], ['Challenges', 'challenges.html'],
    ['Leaderboard', 'leaderboard.html'], ['Events', 'events.html'], ['Resources', 'resources.html'],
    ['About', 'about.html'], ['My space', 'profile.html'],
  ];

  let index = null, hits = [], cursor = -1;

  async function buildIndex() {
    if (index) return index;
    index = PAGES.map(([label, url]) => ({ group: 'Pages', kind: 'page', label, url, tail: 'page', hay: label.toLowerCase() }));
    try {
      const { courses, lessons, quizzes } = await content.all();
      Object.values(courses).forEach(c => index.push({
        group: 'Courses', kind: 'course', label: c.title, url: `course.html?id=${c.id}`,
        tail: c.stage === 'Machine Learning' ? 'ML' : 'data eng.',
        hay: `${c.title} ${c.description} ${(c.skills || []).join(' ')} ${(c.tools || []).join(' ')}`.toLowerCase(),
      }));
      Object.values(lessons).forEach(l => index.push({
        group: 'Lessons', kind: 'lesson', label: l.title, url: `lesson.html?id=${l.id}`,
        tail: courses[l.course]?.title || '', hay: l.title.toLowerCase(),
      }));
      Object.values(quizzes).forEach(q => index.push({
        group: 'Quizzes', kind: 'quiz', label: q.title, url: `quiz.html?id=${q.id}`,
        tail: q.course_title, hay: `${q.title} ${q.course_title}`.toLowerCase(),
      }));
    } catch (_) { /* pages alone still search */ }
    return index;
  }

  const mark = (label, q) => {
    const i = label.toLowerCase().indexOf(q);
    if (i < 0) return esc(label);
    return `${esc(label.slice(0, i))}<mark>${esc(label.slice(i, i + q.length))}</mark>${esc(label.slice(i + q.length))}`;
  };

  function closePanel() {
    searchPanel.hidden = true;
    searchInput.setAttribute('aria-expanded', 'false');
    cursor = -1;
  }

  function paint(q) {
    if (!hits.length) {
      searchPanel.innerHTML = `<p class="search-none">Nothing matches “${esc(q)}”.</p>`;
      searchPanel.hidden = false;
      searchInput.setAttribute('aria-expanded', 'true');
      return;
    }
    let html = '', group = '';
    hits.forEach((h, i) => {
      if (h.group !== group) { group = h.group; html += `<p class="search-group">${group}</p>`; }
      html += `<a class="search-item" role="option" href="${h.url}" aria-selected="${i === cursor}" data-i="${i}">
        ${svg(h.kind)}<b>${mark(h.label, q)}</b>${h.tail ? `<span class="tail">${esc(h.tail)}</span>` : ''}</a>`;
    });
    searchPanel.innerHTML = html;
    searchPanel.hidden = false;
    searchInput.setAttribute('aria-expanded', 'true');
  }

  function move(step) {
    if (!hits.length) return;
    cursor = (cursor + step + hits.length) % hits.length;
    $$('.search-item', searchPanel).forEach((n, i) => {
      n.setAttribute('aria-selected', String(i === cursor));
      if (i === cursor) n.scrollIntoView({ block: 'nearest' });
    });
  }

  let timer = null;
  searchInput.addEventListener('input', () => {
    clearTimeout(timer);
    timer = setTimeout(async () => {
      const q = searchInput.value.trim().toLowerCase();
      if (q.length < 2) { closePanel(); return; }
      const data = await buildIndex();
      const rank = { Pages: 0, Courses: 1, Quizzes: 2, Lessons: 3 };
      hits = data
        .filter(d => d.hay.includes(q))
        .sort((a, b) => {
          const sa = a.label.toLowerCase().startsWith(q) ? 0 : 1;
          const sb = b.label.toLowerCase().startsWith(q) ? 0 : 1;
          return sa - sb || rank[a.group] - rank[b.group] || a.label.length - b.label.length;
        })
        .slice(0, 8);
      cursor = -1;
      paint(q);
    }, 110);
  });

  searchInput.addEventListener('keydown', e => {
    if (e.key === 'ArrowDown') { e.preventDefault(); move(1); }
    else if (e.key === 'ArrowUp') { e.preventDefault(); move(-1); }
    else if (e.key === 'Enter' && cursor >= 0 && hits[cursor]) { e.preventDefault(); location.href = hits[cursor].url; }
    else if (e.key === 'Escape') { searchInput.value = ''; closePanel(); searchInput.blur(); }
  });
  searchInput.addEventListener('focus', () => { if (hits.length && searchInput.value.trim().length > 1) paint(searchInput.value.trim().toLowerCase()); });
  document.addEventListener('click', e => { if (!e.target.closest('.topsearch')) closePanel(); });
  document.addEventListener('keydown', e => {
    if (e.key === '/' && !/^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement?.tagName || '')) {
      e.preventDefault(); searchInput.focus(); searchInput.select();
    }
  });
  buildIndex();
}

/* ---------- live XP ---------- */
function paintXp() {
  const pill = $('#xp-value');
  if (pill) pill.textContent = store.get().xp;
}
paintXp();
document.addEventListener('delmx:state', paintXp);

/* ---------- not-yet-open actions (community invites, etc.) ---------- */
$$('[data-soon]').forEach(b => b.addEventListener('click', e => {
  e.preventDefault();
  toast(b.dataset.soon || 'Coming soon', 'info');
}));

/* ---------- public home bar: menu, section marker, session-aware call to action ---------- */
const homeToggle = $('#homebar-toggle');
const homeLinks = $('#homelinks');
if (homeToggle && homeLinks) {
  homeToggle.addEventListener('click', () => {
    const open = homeLinks.classList.toggle('open');
    homeToggle.setAttribute('aria-expanded', String(open));
    homeToggle.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
  });
  homeLinks.addEventListener('click', e => {
    if (e.target.closest('a')) { homeLinks.classList.remove('open'); homeToggle.setAttribute('aria-expanded', 'false'); }
  });
  const marks = $$('a[href^="#"]', homeLinks);
  const targets = marks.map(a => $(a.getAttribute('href'))).filter(Boolean);
  if (targets.length && 'IntersectionObserver' in window) {
    const spy = new IntersectionObserver(entries => {
      entries.forEach(en => {
        const link = marks.find(a => a.getAttribute('href') === `#${en.target.id}`);
        if (link && en.isIntersecting) { marks.forEach(a => a.classList.remove('on')); link.classList.add('on'); }
      });
    }, { rootMargin: '-45% 0px -50% 0px' });
    targets.forEach(t => spy.observe(t));
  }
}
const homeCta = $('#home-cta');
if (homeCta && session.isIn()) {
  homeCta.textContent = 'Continue';
  homeCta.href = 'path.html';
  homeCta.classList.add('signed');
}

/* ---------- log out: end the session, return to the public site ---------- */
$$('[data-logout]').forEach(btn => btn.addEventListener('click', () => {
  session.signOut();
  toast('Signed out');
  setTimeout(() => { location.href = 'index.html'; }, 450);
}));

/* ---------- demo reset (profile page + keyboard) ---------- */
$$('[data-reset-demo]').forEach(btn => btn.addEventListener('click', () => {
  store.reset();
  toast('Demo progress cleared');
  setTimeout(() => location.reload(), 600);
}));

export { toast as notify };
