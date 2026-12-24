/* ============================================================
   DEMLX — Mentor's usage limits, as the API reports them

   Mentor is open to every signed-in learner on the same terms. The API
   (api/src/mentor.ts on the backend branch) counts questions per learner
   and in total, with the same limits for everyone. When one is reached
   it answers 429 `rate_limited` with Retry-After, and when Mentor is
   switched off it answers 503 `mentor_unavailable`. This file only holds
   what the API last said. The interface never counts questions itself:
   a count worked out in the browser could be wrong, and anyone could
   change it.

   Where the state comes from:
   - a build with VITE_MENTOR_API=on asks GET /api/v1/mentor/limits, a
     proposed endpoint (web/docs/free-access-handoff.md) that reports the
     questions left; if it is missing, nothing is shown;
   - once the Mentor send seam (services/mentor.ts) calls the API, it
     passes on what the answers say: limits.report() for the counts an
     answer carries, limits.pause() for a 429's Retry-After, and
     limits.off() for a 503. Today that seam is still a placeholder and
     reports nothing;
   - nothing else. With no API, or no answer, the state is `unknown` and
     the page says nothing about counts.

   The preview build (no API) can show each state for review, from the
   address bar only (`/mentor?limits=left`, `used`, `busy`, `off`). Each
   such state is labelled as a sample on screen. A build with the API
   ignores the parameter.
   ============================================================ */
import { useSyncExternalStore } from 'react';
import { createStore } from '@/lib/store';

export interface MentorLimits {
  /** questions left before the learner's limit, as the API counts them; null when it does not say */
  remaining: number | null;
  /** the questions every learner has in that period; null alongside `remaining` */
  limit: number | null;
  /** when the count starts again (ISO); null when the API does not say */
  resetsAt: string | null;
  /** a limit has paused asking until this time (ISO), from a 429's Retry-After; null when open */
  pausedUntil: string | null;
}

export type LimitsState =
  | { status: 'unknown' }
  | { status: 'off'; sample: boolean }
  | { status: 'known'; limits: MentorLimits; sample: boolean };

export const MENTOR_API = import.meta.env.VITE_MENTOR_API === 'on';
const ENDPOINT = '/api/v1/mentor/limits';

const UNKNOWN: LimitsState = { status: 'unknown' };
const store = createStore<LimitsState>(UNKNOWN);

const fromNow = (minutes: number) => new Date(Date.now() + minutes * 60000).toISOString();

/** The preview build's sample states: for review only, always labelled. */
function sampleFor(name: string | null): LimitsState {
  const known = (limits: MentorLimits): LimitsState => ({ status: 'known', limits, sample: true });
  switch (name) {
    case 'left': return known({ remaining: 12, limit: 40, resetsAt: fromNow(9 * 60), pausedUntil: null });
    case 'used': return known({ remaining: 0, limit: 40, resetsAt: fromNow(9 * 60), pausedUntil: null });
    case 'busy': return known({ remaining: null, limit: null, resetsAt: null, pausedUntil: fromNow(14) });
    case 'off': return { status: 'off', sample: true };
    default: return UNKNOWN;
  }
}

/** Reads a reply's limits only if every field has the expected shape. */
function parse(body: unknown): MentorLimits | null {
  if (!body || typeof body !== 'object') return null;
  const a = body as Record<string, unknown>;
  const count = (v: unknown) => (v === null || v === undefined ? null : typeof v === 'number' && Number.isInteger(v) && v >= 0 ? v : undefined);
  const time = (v: unknown) => (v === null || v === undefined ? null : typeof v === 'string' && !Number.isNaN(Date.parse(v)) ? v : undefined);
  const remaining = count(a.remaining);
  const limit = count(a.limit);
  const resetsAt = time(a.resetsAt);
  if (remaining === undefined || limit === undefined || resetsAt === undefined) return null;
  // a count without the total (or the other way round) cannot be shown honestly
  if ((remaining === null) !== (limit === null)) return null;
  return { remaining, limit, resetsAt, pausedUntil: null };
}

const current = (): MentorLimits => {
  const s = store.get();
  return s.status === 'known' ? s.limits : { remaining: null, limit: null, resetsAt: null, pausedUntil: null };
};

export const limits = {
  get: store.get,
  subscribe: store.subscribe,

  /** Asks the API, or picks the preview's sample. Never invents a count. */
  async load(search: string): Promise<void> {
    if (!MENTOR_API) {
      store.set(sampleFor(new URLSearchParams(search).get('limits')));
      return;
    }
    try {
      const r = await fetch(ENDPOINT, { credentials: 'same-origin', headers: { Accept: 'application/json' } });
      /* a refused session has ended: the gate sends the learner to sign in */
      if (r.status === 401) { const { session } = await import('@/services/session'); session.expire(); }
      const parsed = r.ok ? parse(await r.json()) : null;
      store.set(parsed ? { status: 'known', limits: parsed, sample: false } : UNKNOWN);
    } catch {
      store.set(UNKNOWN);
    }
  },

  /** For the send seam: the counts an answer carried, checked like any other. */
  report(body: unknown): void {
    const parsed = parse(body);
    if (parsed) store.set({ status: 'known', limits: parsed, sample: false });
  },

  /** For the send seam: a 429 `rate_limited`, with its Retry-After in seconds. */
  pause(retryAfter: number): void {
    const seconds = Number.isFinite(retryAfter) && retryAfter > 0 ? retryAfter : 60;
    const pausedUntil = new Date(Date.now() + seconds * 1000).toISOString();
    store.set({ status: 'known', limits: { ...current(), pausedUntil }, sample: false });
  },

  /** For the send seam: a 503 `mentor_unavailable`. */
  off(): void {
    store.set({ status: 'off', sample: false });
  },
};

export function useMentorLimits(): LimitsState {
  return useSyncExternalStore(limits.subscribe, limits.get, limits.get);
}
