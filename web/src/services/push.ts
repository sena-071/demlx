/* ============================================================
   DEMLX — browser notifications

   This is the real Notification API, not a decoration. The permission
   prompt is the browser's own, and on a grant we raise one actual
   notification so the learner sees the thing work rather than taking
   our word for it.

   What it honestly cannot do yet: reach the learner when DEMLX is
   closed. That needs a push service and a server to send from, neither
   of which exists in this phase. So the copy promises alerts while
   DEMLX is open, and nothing more. [BACKEND] add a service worker and
   a Web Push subscription here when the API lands.
   ============================================================ */
import { createStore } from '@/lib/store';

export type PushState = 'unsupported' | 'default' | 'granted' | 'denied';

function current(): PushState {
  try {
    if (typeof window === 'undefined' || !('Notification' in window)) return 'unsupported';
    return Notification.permission as PushState;
  } catch {
    return 'unsupported';
  }
}

const store = createStore<PushState>(current());

export const pushStore = { subscribe: store.subscribe, get: store.get };

export const push = {
  get: store.get,

  /** The browser's own prompt. Resolves to whatever the learner chose. */
  async request(): Promise<PushState> {
    if (store.get() === 'unsupported') return 'unsupported';
    let result: PushState;
    try {
      result = (await Notification.requestPermission()) as PushState;
    } catch {
      result = current();
    }
    store.set(result);
    if (result === 'granted') show('Notifications are on', 'This is what one looks like.');
    return result;
  },

  /** Raise one now. Silently does nothing unless permission was granted. */
  show,
};

function show(title: string, body: string): void {
  try {
    if (!('Notification' in window) || Notification.permission !== 'granted') return;
    new Notification(title, { body, icon: '/favicon.png', tag: 'demlx' });
  } catch { /* the browser refused; nothing to recover */ }
}
