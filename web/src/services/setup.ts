/* ============================================================
   DEMLX — setup state
   Which tools the learner has confirmed working on their own machine.

   A browser cannot inspect the computer it runs on: nothing here can
   detect Python, an editor or a terminal, and pretending otherwise would
   tell learners their environment is fine when it is not. So the state
   machine is real but the input is the learner's own answer — they run
   the command, read the output, and say what happened. `checking` exists
   for the moment a row is open and waiting on that answer, and is the
   hook a genuine probe would use if one ever becomes possible.
   ============================================================ */
import { createStore, safeStorage } from '@/lib/store';

export type ToolState = 'unknown' | 'checking' | 'ready' | 'missing';

export type SetupState = Record<string, ToolState>;

const KEY = 'demlx.setup.v1';

/** Only settled answers are worth keeping; `checking` is per-visit. */
const PERSISTED: ToolState[] = ['ready', 'missing'];

function read(): SetupState {
  const raw = safeStorage.get(KEY);
  if (!raw) return {};
  try {
    const parsed = JSON.parse(raw) as SetupState;
    return parsed && typeof parsed === 'object' ? parsed : {};
  } catch {
    return {};
  }
}

const store = createStore<SetupState>(read());

export const setupStore = { subscribe: store.subscribe, get: store.get };

function persist(next: SetupState) {
  const keep: SetupState = {};
  for (const [id, state] of Object.entries(next)) {
    if (PERSISTED.includes(state)) keep[id] = state;
  }
  safeStorage.set(KEY, JSON.stringify(keep));
}

export const setup = {
  get: store.get,

  stateOf: (id: string): ToolState => store.get()[id] ?? 'unknown',

  mark(id: string, state: ToolState): SetupState {
    const next = { ...store.get(), [id]: state };
    persist(next);
    store.set(next);
    return next;
  },

  reset(): SetupState {
    safeStorage.remove(KEY);
    store.set({});
    return {};
  },
};

/** How many of `ids` the learner has confirmed working. */
export function readyCount(state: SetupState, ids: string[]): number {
  return ids.filter(id => state[id] === 'ready').length;
}
