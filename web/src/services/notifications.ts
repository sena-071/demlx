/* ============================================================
   DEMLX — notifications
   PHASE NOTE: the list lives in localStorage, seeded once, so the bell
   works with no server. [BACKEND] swap the four marked functions for
   GET /api/notifications, POST /api/notifications/:id/read,
   POST /api/notifications/read-all and DELETE /api/notifications/:id.
   Nothing else has to change.

   What is stored is only what the learner did — which notices they
   read, which they dismissed — keyed by id. The copy and the
   timestamps always come from the seed. Storing whole notices meant a
   returning learner saw "12 minutes ago" frozen as a date weeks old,
   and editing the seed changed nothing until storage was cleared.
   ============================================================ */
import type { Notice, Preferences } from '@/types';
import { createStore, safeStorage } from '@/lib/store';
import { seedNotices } from '@/data/notifications';

const KEY = 'demlx.notices.v2';
const LEGACY_KEY = 'demlx.notices.v1';

/** What the learner did to a notice, which is all we persist. */
interface Mark { read?: boolean; dismissed?: boolean }

type Marks = Record<string, Mark>;

function readMarks(): Marks {
  const raw = safeStorage.get(KEY);
  if (raw) {
    try {
      const saved = JSON.parse(raw) as Marks;
      if (saved && typeof saved === 'object') return saved;
    } catch { /* fall through to the migration */ }
  }
  return migrate();
}

/** v1 stored whole notices; keep the read flags and drop the rest. */
function migrate(): Marks {
  const raw = safeStorage.get(LEGACY_KEY);
  if (!raw) return {};
  try {
    const old = JSON.parse(raw) as Notice[];
    if (!Array.isArray(old)) return {};
    const marks: Marks = {};
    old.forEach(n => { if (n && n.id && n.read) marks[n.id] = { read: true }; });
    writeMarks(marks);
    safeStorage.remove(LEGACY_KEY);
    return marks;
  } catch {
    return {};
  }
}

function writeMarks(marks: Marks): void {
  safeStorage.set(KEY, JSON.stringify(marks));
}

/** [BACKEND] becomes GET /api/notifications */
function compose(): Notice[] {
  const marks = readMarks();
  return seedNotices()
    .map(notice => ({ ...notice, ...marks[notice.id] }))
    .filter(notice => !notice.dismissed);
}

const store = createStore<Notice[]>(compose());

export const noticeStore = { subscribe: store.subscribe, get: store.get };

function mark(ids: string[], change: Mark): void {
  const marks = readMarks();
  ids.forEach(id => { marks[id] = { ...marks[id], ...change }; });
  writeMarks(marks);
  store.set(compose());
}

export const notices = {
  get: store.get,

  /** [BACKEND] POST /api/notifications/:id/read */
  markRead(id: string): void {
    mark([id], { read: true });
  },

  /** [BACKEND] POST /api/notifications/read-all */
  markAllRead(): void {
    mark(store.get().filter(n => !n.read).map(n => n.id), { read: true });
  },

  /** [BACKEND] DELETE /api/notifications/:id */
  dismiss(id: string): void {
    mark([id], { dismissed: true, read: true });
  },

  /** wipes what the learner did; the next read starts from the seed again */
  reset(): void {
    safeStorage.remove(KEY);
    safeStorage.remove(LEGACY_KEY);
    store.set(compose());
  },
};

/**
 * Account notices always show. The other two streams follow the
 * switches the learner set in Settings, newest first.
 */
export function visibleNotices(list: Notice[], prefs: Preferences): Notice[] {
  return list
    .filter(n => {
      if (n.kind === 'release') return prefs.notifyReleases;
      if (n.kind === 'event') return prefs.notifyEvents;
      return true;
    })
    .sort((a, b) => b.at.localeCompare(a.at));
}

export const unreadCount = (list: Notice[]): number =>
  list.reduce((total, n) => total + (n.read ? 0 : 1), 0);

/** Which recency heading a notice sits under. */
export type Bucket = 'today' | 'week' | 'earlier';

export function bucketOf(iso: string, now = Date.now()): Bucket {
  const age = now - new Date(iso).getTime();
  if (age < 24 * 3_600_000) return 'today';
  if (age < 7 * 24 * 3_600_000) return 'week';
  return 'earlier';
}

/** The visible list cut into its recency groups, order preserved. */
export function groupNotices(list: Notice[]): Array<{ bucket: Bucket; items: Notice[] }> {
  const groups: Array<{ bucket: Bucket; items: Notice[] }> = [];
  list.forEach(notice => {
    const bucket = bucketOf(notice.at);
    const last = groups[groups.length - 1];
    if (last && last.bucket === bucket) last.items.push(notice);
    else groups.push({ bucket, items: [notice] });
  });
  return groups;
}
