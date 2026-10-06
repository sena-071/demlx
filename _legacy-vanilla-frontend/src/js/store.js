/* ============================================================
   DELMX — front-end data + demo state
   PHASE NOTE: this layer is deliberately front-end only. Content is read
   from static JSON exported from the existing course files; progress is
   kept in localStorage so every interaction works without a backend.
   Swap the two functions marked [BACKEND] when the API phase starts.
   ============================================================ */

const DATA_BASE = new URL('../data/', import.meta.url);
const KEY = 'delmx.demo.v1';

/* ---------- content [BACKEND: replace with API calls] ---------- */
const cache = new Map();
async function load(name) {
  if (!cache.has(name)) {
    cache.set(name, fetch(new URL(`${name}.json`, DATA_BASE)).then(r => {
      if (!r.ok) throw new Error(`${name}: ${r.status}`);
      return r.json();
    }));
  }
  return cache.get(name);
}
export const content = {
  courses: () => load('courses'),
  curricula: () => load('curricula'),
  lessons: () => load('lessons'),
  quizzes: () => load('quizzes'),
  async all() {
    const [courses, curricula, lessons, quizzes] = await Promise.all([
      this.courses(), this.curricula(), this.lessons(), this.quizzes(),
    ]);
    return { courses, curricula, lessons, quizzes };
  },
};

export const TRACKS = [
  { id: 'data-engineering', name: 'Data Engineering', blurb: 'Move data from messy sources into clean, tested tables that other people can trust.' },
  { id: 'machine-learning', name: 'Machine Learning', blurb: 'Turn those tables into models that predict, and learn how to judge whether they are any good.' },
];
export const trackId = name => (name === 'Machine Learning' ? 'machine-learning' : 'data-engineering');

/* ---------- demo state ---------- */
const BLANK = {
  name: 'Yezid',
  handle: 'y4kz8',
  bio: '',
  avatar: '',
  joined: '2026-09-07',
  enrolled: [],
  lessons: {},     // lessonId -> iso date
  exercises: {},   // exerciseId -> true
  quizzes: {},     // quizId -> { score, total, pct, at }
  xp: 0,
  streak: 1,
};

function read() {
  try {
    const raw = localStorage.getItem(KEY);
    if (!raw) return { ...BLANK };
    return { ...BLANK, ...JSON.parse(raw) };
  } catch (_) {
    return { ...BLANK };
  }
}
let state = read();

function persist() {
  try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (_) {}
  document.dispatchEvent(new CustomEvent('delmx:state', { detail: state }));
}

export const XP = { lesson: 10, exercise: 15, quiz: 30 };

export const store = {
  get() { return state; },

  reset() { state = { ...BLANK }; persist(); },

  saveProfile({ name, handle, bio, avatar }) {
    if (name) state.name = name;
    if (handle) state.handle = handle;
    if (bio !== undefined) state.bio = bio;
    if (avatar !== undefined) state.avatar = avatar;
    persist();
  },

  isEnrolled(courseId) { return state.enrolled.includes(courseId); },
  enroll(courseId) {
    if (!state.enrolled.includes(courseId)) { state.enrolled.push(courseId); persist(); }
  },

  lessonDone(id) { return Boolean(state.lessons[id]); },
  completeLesson(id, courseId) {
    if (state.lessons[id]) return false;
    state.lessons[id] = new Date().toISOString();
    state.xp += XP.lesson;
    if (courseId) this.enroll(courseId);
    persist();
    return true;
  },
  uncompleteLesson(id) {
    if (!state.lessons[id]) return false;
    delete state.lessons[id];
    state.xp = Math.max(0, state.xp - XP.lesson);
    persist();
    return true;
  },

  exerciseDone(id) { return Boolean(state.exercises[id]); },
  completeExercise(id) {
    if (state.exercises[id]) return false;
    state.exercises[id] = true;
    state.xp += XP.exercise;
    persist();
    return true;
  },

  quizResult(id) { return state.quizzes[id] || null; },
  saveQuiz(id, score, total) {
    const pct = total ? Math.round((score / total) * 100) : 0;
    const prev = state.quizzes[id];
    const best = prev && prev.pct > pct ? prev : { score, total, pct, at: new Date().toISOString() };
    if (!prev) state.xp += XP.quiz;
    state.quizzes[id] = best;
    persist();
    return best;
  },

  /* ---------- derived ---------- */
  courseProgress(courseId, curriculum) {
    const items = (curriculum || []).flatMap(m => m.lessons);
    const lessons = items.filter(i => (i.type || 'lesson') === 'lesson');
    const quizzes = items.filter(i => i.type === 'quiz');
    const doneLessons = lessons.filter(l => this.lessonDone(l.id)).length;
    const doneQuizzes = quizzes.filter(q => this.quizResult(q.id)).length;
    const total = lessons.length + quizzes.length;
    const done = doneLessons + doneQuizzes;
    return {
      total, done, lessons: lessons.length, doneLessons, quizzes: quizzes.length, doneQuizzes,
      pct: total ? Math.round((done / total) * 100) : 0,
      started: done > 0 || this.isEnrolled(courseId),
      complete: total > 0 && done === total,
    };
  },

  nextItem(curriculum) {
    for (const module of curriculum || []) {
      for (const item of module.lessons) {
        const done = item.type === 'quiz' ? this.quizResult(item.id) : this.lessonDone(item.id);
        if (!done) return { ...item, module: module.id, moduleTitle: module.title };
      }
    }
    return null;
  },

  totals(courses, curricula) {
    let lessons = 0, done = 0;
    for (const id of Object.keys(courses || {})) {
      const p = this.courseProgress(id, curricula[id]);
      lessons += p.total; done += p.done;
    }
    const quizzes = Object.keys(state.quizzes).length;
    const avg = quizzes
      ? Math.round(Object.values(state.quizzes).reduce((a, q) => a + q.pct, 0) / quizzes)
      : 0;
    return { lessons, done, pct: lessons ? Math.round((done / lessons) * 100) : 0, quizzes, avg, xp: state.xp };
  },

  tier() {
    const tiers = [
      { key: 'novice', name: 'Novice', min: 0 },
      { key: 'apprentice', name: 'Apprentice', min: 30 },
      { key: 'explorer', name: 'Explorer', min: 80 },
      { key: 'builder', name: 'Builder', min: 150 },
      { key: 'engineer', name: 'Engineer', min: 300 },
      { key: 'elite', name: 'Elite', min: 500 },
    ];
    const current = [...tiers].reverse().find(t => state.xp >= t.min) || tiers[0];
    const next = tiers[tiers.indexOf(current) + 1] || null;
    return { tiers, current, next, toNext: next ? next.min - state.xp : 0 };
  },
};

/* demo leaderboard: clearly labelled sample rows in the UI */

/* ---------- small helpers shared by pages ---------- */
/* ------------------------------------------------------------------
   session — simulated for this front-end phase.
   It only records that someone signed in, so the shell can switch
   between the public site and the authenticated product. The real
   session lives on the server and is wired up in the backend phase.
   ------------------------------------------------------------------ */
const SESSION_KEY = 'delmx.session.v1';
export const session = {
  get() {
    try { return JSON.parse(localStorage.getItem(SESSION_KEY) || 'null'); } catch (_) { return null; }
  },
  isIn() { return !!this.get(); },
  signIn(info = {}) {
    const who = { email: info.email || '', name: info.name || state.name, at: Date.now() };
    try { localStorage.setItem(SESSION_KEY, JSON.stringify(who)); } catch (_) {}
    return who;
  },
  signOut() { try { localStorage.removeItem(SESSION_KEY); } catch (_) {} },
};

/* ------------------------------------------------------------------
   preferences — per-account settings. Local for now; they move to the
   account record on the server in the backend phase.
   ------------------------------------------------------------------ */
const PREFS_KEY = 'delmx.prefs.v1';
const PREFS_DEFAULT = {
  compactText: false,
  notifyReleases: true,
  notifyEvents: true,
  notifyDigest: false,
  showOnBoard: true,
  showBio: true,
};
export const prefs = {
  get() {
    try { return { ...PREFS_DEFAULT, ...JSON.parse(localStorage.getItem(PREFS_KEY) || '{}') }; }
    catch (_) { return { ...PREFS_DEFAULT }; }
  },
  set(patch) {
    const next = { ...this.get(), ...patch };
    try { localStorage.setItem(PREFS_KEY, JSON.stringify(next)); } catch (_) {}
    document.dispatchEvent(new CustomEvent('delmx:prefs', { detail: next }));
    return next;
  },
  clear() { try { localStorage.removeItem(PREFS_KEY); } catch (_) {} },
};

export const el = (tag, attrs = {}, ...kids) => {
  const n = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v === null || v === undefined || v === false) continue;
    if (k === 'class') n.className = v;
    else if (k === 'html') n.innerHTML = v;
    else if (k === 'text') n.textContent = v;
    else if (k.startsWith('on')) n.addEventListener(k.slice(2), v);
    else n.setAttribute(k, v === true ? '' : v);
  }
  for (const kid of kids.flat()) {
    if (kid === null || kid === undefined || kid === false) continue;
    n.append(kid.nodeType ? kid : document.createTextNode(kid));
  }
  return n;
};
/* turn an svg string into a node, so icons can be passed as children */
export const ico = html => {
  const holder = document.createElement('span');
  holder.style.display = 'inline-flex';
  holder.innerHTML = html;
  return holder.firstElementChild || holder;
};
export const $ = (s, r = document) => r.querySelector(s);
export const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
export const param = k => new URLSearchParams(location.search).get(k);
export const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
export const initials = name => name.split(/\s+/).map(w => w[0]).join('').slice(0, 2).toUpperCase();
