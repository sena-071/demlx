/* ============================================================
   DEMLX — learner progress
   PHASE NOTE: progress lives in localStorage so the product works with
   no backend. The store is immutable and observable, which is what
   React needs; when the API arrives only the read/persist pair change.
   ============================================================ */
import type {
  CourseProgress, Curriculum, CurriculumItem, Module, NextItem, Profile, QuizResult, TierState, Totals,
  Course, ContentLibrary,
} from '@/types';
import { createStore } from '@/lib/store';

const KEY = 'demlx.demo.v1';

/* Challenges and events award XP too; those two open with a later
   release, so nothing grants them yet. The ranks are graded for the
   whole total, not for lessons alone. */
export const XP = { lesson: 10, exercise: 15, quiz: 30, challenge: 150, event: 75 } as const;

export const BLANK_PROFILE: Profile = {
  name: 'Yezid',
  handle: 'y4kz8',
  bio: '',
  avatar: '',
  joined: '2026-09-07',
  enrolled: [],
  lessons: {},
  exercises: {},
  quizzes: {},
  xp: 0,
  streak: 1,
};

/** A stored collection is only usable if it really is a plain object. */
function asRecord<T>(value: unknown, fallback: T): T {
  return value && typeof value === 'object' && !Array.isArray(value) ? (value as T) : fallback;
}

/*
 * A saved profile can predate the current shape, be hand-edited, or have
 * been half-written. Spreading it over the blank one is not enough on its
 * own: a key that is present but null overwrites the default rather than
 * falling back to it, and the first lookup through it then throws during
 * render - which blanks the entire app rather than losing one number. So
 * every collection is checked instead of trusted.
 *
 * This runs on anything from outside the store, which is storage AND the
 * file an learner hands to Restore - the same shape arrives from both, so
 * the same guard has to cover both.
 */
function sanitise(saved: unknown): Profile {
  const merged = { ...BLANK_PROFILE, ...asRecord<Partial<Profile>>(saved, {}) };
  const text = (value: unknown, fallback: string): string =>
    typeof value === 'string' ? value : fallback;
  return {
    ...merged,
    /* strings are read with .trim() during render, so a null here throws
       exactly like a null collection does */
    name: text(merged.name, BLANK_PROFILE.name),
    handle: text(merged.handle, BLANK_PROFILE.handle),
    bio: text(merged.bio, BLANK_PROFILE.bio),
    avatar: text(merged.avatar, BLANK_PROFILE.avatar),
    joined: text(merged.joined, BLANK_PROFILE.joined),
    lessons: asRecord(merged.lessons, {}),
    exercises: asRecord(merged.exercises, {}),
    quizzes: asRecord(merged.quizzes, {}),
    enrolled: Array.isArray(merged.enrolled) ? merged.enrolled.filter(id => typeof id === 'string') : [],
    xp: Number.isFinite(merged.xp) ? Math.max(0, Number(merged.xp)) : 0,
    streak: Number.isFinite(merged.streak) ? Math.max(0, Number(merged.streak)) : 1,
  };
}

function read(): Profile {
  try {
    const raw = localStorage.getItem(KEY);
    if (!raw) return { ...BLANK_PROFILE };
    return sanitise(JSON.parse(raw) as Partial<Profile>);
  } catch {
    return { ...BLANK_PROFILE };
  }
}

function write(next: Profile) {
  try { localStorage.setItem(KEY, JSON.stringify(next)); } catch { /* private mode */ }
}

const store = createStore<Profile>(read());

/** Subscribe / read for React (useSyncExternalStore). */
export const progressStore = {
  subscribe: store.subscribe,
  get: store.get,
};

function update(fn: (current: Profile) => Profile) {
  const next = fn(store.get());
  write(next);
  store.set(next);
  return next;
}

export const progress = {
  get: store.get,

  reset() { return update(() => ({ ...BLANK_PROFILE })); },

  saveProfile(patch: Partial<Pick<Profile, 'name' | 'handle' | 'bio' | 'avatar'>>) {
    return update(current => ({ ...current, ...patch }));
  },

  /**
   * Puts back a profile read from an export file, filling any gaps.
   * The file came off somebody's disk and may have been edited by hand,
   * so it goes through the same guard as stored state rather than being
   * trusted: a `"lessons": null` in the file used to be written straight
   * through and throw on the next render.
   */
  restore(saved: Partial<Profile>) {
    return update(() => sanitise(saved));
  },

  /* ---------- enrolment ---------- */
  isEnrolled: (courseId: string) => store.get().enrolled.includes(courseId),

  enroll(courseId: string) {
    return update(current => current.enrolled.includes(courseId)
      ? current
      : { ...current, enrolled: [...current.enrolled, courseId] });
  },

  /* ---------- lessons ---------- */
  lessonDone: (id: string) => Boolean(store.get().lessons[id]),

  completeLesson(id: string, courseId?: string) {
    if (store.get().lessons[id]) return false;
    update(current => ({
      ...current,
      lessons: { ...current.lessons, [id]: new Date().toISOString() },
      xp: current.xp + XP.lesson,
      enrolled: courseId && !current.enrolled.includes(courseId)
        ? [...current.enrolled, courseId]
        : current.enrolled,
    }));
    return true;
  },

  uncompleteLesson(id: string) {
    if (!store.get().lessons[id]) return false;
    update(current => {
      const lessons = { ...current.lessons };
      delete lessons[id];
      return { ...current, lessons, xp: Math.max(0, current.xp - XP.lesson) };
    });
    return true;
  },

  /* ---------- exercises ---------- */
  exerciseDone: (key: string) => Boolean(store.get().exercises[key]),

  /** `award` is false once the solution has been read: the work is
      recorded, but the XP is not given for copying an answer. */
  completeExercise(key: string, award = true) {
    if (store.get().exercises[key]) return false;
    update(current => ({
      ...current,
      exercises: { ...current.exercises, [key]: true },
      xp: award ? current.xp + XP.exercise : current.xp,
    }));
    return true;
  },

  /* ---------- quizzes ---------- */
  quizResult: (id: string): QuizResult | null => store.get().quizzes[id] ?? null,

  saveQuiz(id: string, score: number, total: number): QuizResult {
    const pct = total ? Math.round((score / total) * 100) : 0;
    const previous = store.get().quizzes[id];
    const attempt: QuizResult = { score, total, pct, at: new Date().toISOString() };
    const best = previous && previous.pct > pct ? previous : attempt;
    update(current => ({
      ...current,
      quizzes: { ...current.quizzes, [id]: best },
      xp: previous ? current.xp : current.xp + XP.quiz,
    }));
    return best;
  },
};

/* ------------------------------------------------------------------
   Derived values. Pure functions of (profile, content) so components
   can call them during render without touching storage.
   ------------------------------------------------------------------ */

/** The items that count towards progress, split by kind: anything that is not a lesson or a quiz is left out. */
function countable(items: CurriculumItem[]) {
  return {
    lessons: items.filter(i => (i.type ?? 'lesson') === 'lesson'),
    quizzes: items.filter(i => i.type === 'quiz'),
  };
}

/** One module's progress, counted by the same rules as courseProgress. */
export function moduleProgress(profile: Profile, module: Module): { total: number; done: number } {
  const { lessons, quizzes } = countable(module.lessons);
  const done = lessons.filter(l => Boolean(profile.lessons[l.id])).length
    + quizzes.filter(q => Boolean(profile.quizzes[q.id])).length;
  return { total: lessons.length + quizzes.length, done };
}

export function courseProgress(profile: Profile, courseId: string, curriculum: Curriculum = []): CourseProgress {
  const { lessons, quizzes } = countable(curriculum.flatMap(m => m.lessons));
  const doneLessons = lessons.filter(l => Boolean(profile.lessons[l.id])).length;
  const doneQuizzes = quizzes.filter(q => Boolean(profile.quizzes[q.id])).length;
  const total = lessons.length + quizzes.length;
  const done = doneLessons + doneQuizzes;
  return {
    total, done,
    lessons: lessons.length, doneLessons,
    quizzes: quizzes.length, doneQuizzes,
    pct: total ? Math.round((done / total) * 100) : 0,
    started: done > 0 || profile.enrolled.includes(courseId),
    complete: total > 0 && done === total,
  };
}

export function nextItem(profile: Profile, curriculum: Curriculum = []): NextItem | null {
  for (const module of curriculum) {
    for (const item of module.lessons) {
      const done = item.type === 'quiz' ? profile.quizzes[item.id] : profile.lessons[item.id];
      if (!done) return { ...item, module: module.id, moduleTitle: module.title };
    }
  }
  return null;
}

/** How today is going against the learner's own daily goal. */
export function goalToday(profile: Profile, goal: number): { done: number; goal: number; pct: number } {
  const today = new Date().toDateString();
  const done = Object.values(profile.lessons)
    .filter(at => new Date(at).toDateString() === today).length;
  const target = Math.max(1, goal);
  return { done, goal: target, pct: Math.min(100, Math.round((done / target) * 100)) };
}

export function totals(profile: Profile, lib: ContentLibrary): Totals {
  let lessons = 0, done = 0;
  for (const id of Object.keys(lib.courses)) {
    const p = courseProgress(profile, id, lib.curricula[id]);
    lessons += p.total; done += p.done;
  }
  const quizzes = Object.keys(profile.quizzes).length;
  const avg = quizzes
    ? Math.round(Object.values(profile.quizzes).reduce((a, q) => a + q.pct, 0) / quizzes)
    : 0;
  return { lessons, done, pct: lessons ? Math.round((done / lessons) * 100) : 0, quizzes, avg, xp: profile.xp };
}

const TIERS = [
  { key: 'novice', name: 'Novice', min: 0 },
  { key: 'apprentice', name: 'Apprentice', min: 200 },
  { key: 'explorer', name: 'Explorer', min: 600 },
  { key: 'builder', name: 'Builder', min: 1200 },
  { key: 'engineer', name: 'Engineer', min: 2400 },
  { key: 'elite', name: 'Elite', min: 4000 },
];

export function tierOf(profile: Profile): TierState {
  const current = [...TIERS].reverse().find(t => profile.xp >= t.min) ?? TIERS[0];
  const next = TIERS[TIERS.indexOf(current) + 1] ?? null;
  const fill = next ? Math.min(1, Math.max(0, (profile.xp - current.min) / (next.min - current.min))) : 1;
  return { tiers: TIERS, current, next, toNext: next ? next.min - profile.xp : 0, fill };
}

/** Courses grouped by track with their aggregate progress. */
export function trackProgress(profile: Profile, lib: ContentLibrary, trackName: string) {
  const list: Course[] = Object.values(lib.courses).filter(c => c.stage === trackName);
  let total = 0, done = 0, complete = 0;
  list.forEach(c => {
    const p = courseProgress(profile, c.id, lib.curricula[c.id]);
    total += p.total; done += p.done;
    if (p.complete) complete += 1;
  });
  return { courses: list, count: list.length, total, done, complete, pct: total ? Math.round((done / total) * 100) : 0 };
}
