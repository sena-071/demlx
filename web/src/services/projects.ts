/* ============================================================
   DEMLX — projects
   The project briefs come from public/data/projects.json. What the
   learner does with them is kept in two honest places:

   milestone ticks, notes and drafts live on this device only
   (localStorage), and the page says so: nothing about them is a
   submission, and nothing is graded.

   The server already stores a written submission for two projects
   (server_id: pipeline-audit, model-drift) through GET /api/v1/projects
   and PUT /api/v1/projects/:id. Wiring the workspace to them, and
   everything a server could add (milestones, feedback, the other
   projects), belongs to the student-area phase and is described in
   docs/part03-backend-handoff.md.
   ============================================================ */
import { createStore, safeStorage } from '@/lib/store';
import type { Project, ProjectLibrary } from '@/types';
import { getJson, staticUrl } from './api';

/* ---------- the briefs ---------- */

let libraryPromise: Promise<ProjectLibrary> | null = null;

export function loadProjects(): Promise<ProjectLibrary> {
  if (!libraryPromise) {
    libraryPromise = getJson<ProjectLibrary>(staticUrl('projects.json'));
    libraryPromise.catch(() => { libraryPromise = null; });
  }
  return libraryPromise;
}

/* ---------- work kept on this device ---------- */

const KEY = 'demlx.projects.v1';
/** Matches the server's limit for a submission (api/src/community.ts). */
export const SUBMISSION_MAX = 12000;

export interface ProjectWork {
  /** ISO date the learner opened the workspace with Start */
  started: string;
  /** ISO date of the last change */
  updated: string;
  /** milestone id -> ISO date it was ticked */
  milestones: Record<string, string>;
  /** the learner's own notes or draft write-up */
  notes: string;
}

type WorkMap = Record<string, ProjectWork>;

const isIso = (v: unknown): v is string => typeof v === 'string' && !Number.isNaN(Date.parse(v));

/** Stored state may be old, hand-edited or half-written: keep only what is well formed. */
function sanitise(raw: unknown): WorkMap {
  if (!raw || typeof raw !== 'object' || Array.isArray(raw)) return {};
  const out: WorkMap = {};
  for (const [id, value] of Object.entries(raw as Record<string, unknown>)) {
    const w = value as Partial<ProjectWork> | null;
    if (!w || typeof w !== 'object' || !isIso(w.started)) continue;
    const milestones: Record<string, string> = {};
    if (w.milestones && typeof w.milestones === 'object') {
      for (const [m, at] of Object.entries(w.milestones)) if (isIso(at)) milestones[m] = at;
    }
    out[id] = {
      started: w.started,
      updated: isIso(w.updated) ? w.updated : w.started,
      milestones,
      notes: typeof w.notes === 'string' ? w.notes.slice(0, SUBMISSION_MAX) : '',
    };
  }
  return out;
}

function read(): WorkMap {
  try { return sanitise(JSON.parse(safeStorage.get(KEY) ?? '{}')); } catch { return {}; }
}

const store = createStore<WorkMap>(read());

function update(id: string, fn: (current: ProjectWork) => ProjectWork) {
  const now = new Date().toISOString();
  const all = store.get();
  const current = all[id] ?? { started: now, updated: now, milestones: {}, notes: '' };
  const next = { ...all, [id]: { ...fn(current), updated: now } };
  safeStorage.set(KEY, JSON.stringify(next));
  store.set(next);
}

export const projectWork = {
  subscribe: store.subscribe,
  get: store.get,

  start(id: string) {
    if (!store.get()[id]) update(id, w => w);
  },

  toggleMilestone(id: string, milestoneId: string) {
    update(id, w => {
      const milestones = { ...w.milestones };
      if (milestones[milestoneId]) delete milestones[milestoneId];
      else milestones[milestoneId] = new Date().toISOString();
      return { ...w, milestones };
    });
  },

  saveNotes(id: string, notes: string) {
    update(id, w => ({ ...w, notes: notes.slice(0, SUBMISSION_MAX) }));
  },

  /** Forget this device's work on one project. */
  clear(id: string) {
    const next = { ...store.get() };
    delete next[id];
    safeStorage.set(KEY, JSON.stringify(next));
    store.set(next);
  },
};

export type ProjectStatus = 'not-started' | 'in-progress' | 'complete';

export function projectStatus(project: Project, work: ProjectWork | undefined): ProjectStatus {
  if (!work) return 'not-started';
  const done = project.milestones.filter(m => work.milestones[m.id]).length;
  return done === project.milestones.length ? 'complete' : 'in-progress';
}

export function milestonesDone(project: Project, work: ProjectWork | undefined): number {
  return work ? project.milestones.filter(m => work.milestones[m.id]).length : 0;
}
