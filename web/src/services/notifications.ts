/* ============================================================
   DEMLX — notifications
   PHASE NOTE: the list lives in localStorage, seeded once, so the bell
   works with no server. [BACKEND] swap the three marked functions for
   GET /api/notifications, POST /api/notifications/:id/read and
   POST /api/notifications/read-all. Nothing else has to change.
   ============================================================ */
import type { Notice, Preferences } from '@/types';
import { createStore, safeStorage } from '@/lib/store';
import { seedNotices } from '@/data/notifications';

const KEY = 'demlx.notices.v1';

/** [BACKEND] becomes GET /api/notifications */
function read(): Notice[] {
  const raw = safeStorage.get(KEY);
  if (raw) {
    try {
      const saved = JSON.parse(raw) as Notice[];
      if (Array.isArray(saved)) return saved;
    } catch { /* fall through to a fresh seed */ }
  }
  const fresh = seedNotices();
  write(fresh);
  return fresh;
}

function write(list: Notice[]): void {
  safeStorage.set(KEY, JSON.stringify(list));
}

const store = createStore<Notice[]>(read());

export const noticeStore = { subscribe: store.subscribe, get: store.get };

function update(fn: (current: Notice[]) => Notice[]): void {
  const next = fn(store.get());
  write(next);
  store.set(next);
}

export const notices = {
  get: store.get,

  /** [BACKEND] POST /api/notifications/:id/read */
  markRead(id: string): void {
    update(list => list.map(n => (n.id === id ? { ...n, read: true } : n)));
  },

  /** [BACKEND] POST /api/notifications/read-all */
  markAllRead(): void {
    update(list => list.map(n => (n.read ? n : { ...n, read: true })));
  },

  /** wipes the local list; the next read seeds it again */
  reset(): void {
    safeStorage.remove(KEY);
    store.set(read());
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
