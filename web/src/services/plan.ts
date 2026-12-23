/* ============================================================
   DEMLX — the learner's plan and Mentor allowance, as the API reports them

   PROPOSED CONTRACT, NOT BUILT ON THE API YET (web/docs/plans-handoff.md).
   The API decides plans, entitlements, referral rewards and the Mentor
   allowance; this file only holds what it last said. The interface never
   counts questions itself: a count it worked out could be wrong, and
   anyone could change it in the browser.

   Where the numbers come from:
   - a build with VITE_MENTOR_API=on asks GET /api/v1/mentor/allowance;
   - once the Mentor send seam (services/mentor.ts) calls the API, it
     passes on what the answers carry through allowance.report(): an
     updated allowance, after 403 `mentor_allowance_used` or 429
     `rate_limited` with Retry-After (the fair-use / shared-capacity pause).
     Today that seam is still a placeholder and reports nothing;
   - nothing else. With no API, or no answer, the state is `unknown` and the
     page says nothing about counts.

   The preview build (no API) can show each state for review, from the
   address bar only (`/mentor?allowance=free-new`, `free-left`, `free-used`,
   `pro-paused`, `referral-paused`), and every such state is labelled as a
   sample on screen. A build with the API ignores the parameter.
   ============================================================ */
import { useSyncExternalStore } from 'react';
import { createStore } from '@/lib/store';
import type { PlanId } from '@/data/plans';

export interface MentorAllowance {
  plan: PlanId;
  /** questions the plan includes in total; null when there is no fixed number (Pro, under fair use) */
  included: number | null;
  /** questions left, as the API counts them; null alongside `included` */
  remaining: number | null;
  /** fair use or the shared capacity has paused asking until this time (ISO); null when open */
  pausedUntil: string | null;
  /** Referral Pro: when the Pro time earned from referrals ends (ISO); null otherwise */
  proUntil: string | null;
}

export type AllowanceState =
  | { status: 'unknown' }
  | { status: 'known'; allowance: MentorAllowance; sample: boolean };

export const MENTOR_API = import.meta.env.VITE_MENTOR_API === 'on';
const ENDPOINT = '/api/v1/mentor/allowance';

const UNKNOWN: AllowanceState = { status: 'unknown' };
const store = createStore<AllowanceState>(UNKNOWN);

const minutesFromNow = (m: number) => new Date(Date.now() + m * 60000).toISOString();
const daysFromNow = (d: number) => new Date(Date.now() + d * 86400000).toISOString();

/** The preview build's sample states: for review only, always labelled. */
function sampleFor(name: string | null): MentorAllowance | null {
  switch (name) {
    case 'free-new': return { plan: 'free', included: 3, remaining: 3, pausedUntil: null, proUntil: null };
    case 'free-left': return { plan: 'free', included: 3, remaining: 1, pausedUntil: null, proUntil: null };
    case 'free-used': return { plan: 'free', included: 3, remaining: 0, pausedUntil: null, proUntil: null };
    case 'pro-paused': return { plan: 'pro', included: null, remaining: null, pausedUntil: minutesFromNow(14), proUntil: null };
    case 'referral-paused':
      return { plan: 'referral', included: null, remaining: null, pausedUntil: minutesFromNow(14), proUntil: daysFromNow(9) };
    default: return null;
  }
}

/** Reads a reply's allowance only if every field has the expected shape. */
function parse(body: unknown): MentorAllowance | null {
  if (!body || typeof body !== 'object') return null;
  const a = body as Record<string, unknown>;
  const plan = a.plan === 'free' || a.plan === 'pro' || a.plan === 'referral' ? a.plan : null;
  const count = (v: unknown) => (v === null ? null : typeof v === 'number' && Number.isInteger(v) && v >= 0 ? v : undefined);
  const time = (v: unknown) => (v === null || v === undefined ? null : typeof v === 'string' && !Number.isNaN(Date.parse(v)) ? v : undefined);
  const included = count(a.included);
  const remaining = count(a.remaining);
  const pausedUntil = time(a.pausedUntil);
  const proUntil = time(a.proUntil);
  if (!plan || included === undefined || remaining === undefined || pausedUntil === undefined || proUntil === undefined) return null;
  return { plan, included, remaining, pausedUntil, proUntil };
}

export const allowance = {
  get: store.get,
  subscribe: store.subscribe,

  /** Asks the API, or picks the preview's sample. Never invents a count. */
  async load(search: string): Promise<void> {
    if (!MENTOR_API) {
      const sample = sampleFor(new URLSearchParams(search).get('allowance'));
      store.set(sample ? { status: 'known', allowance: sample, sample: true } : UNKNOWN);
      return;
    }
    try {
      const r = await fetch(ENDPOINT, { credentials: 'same-origin', headers: { Accept: 'application/json' } });
      const parsed = r.ok ? parse(await r.json()) : null;
      store.set(parsed ? { status: 'known', allowance: parsed, sample: false } : UNKNOWN);
    } catch {
      store.set(UNKNOWN);
    }
  },

  /** For the send seam: the allowance an answer carried, checked like any other. */
  report(body: unknown): void {
    const parsed = parse(body);
    if (parsed) store.set({ status: 'known', allowance: parsed, sample: false });
  },
};

export function useAllowance(): AllowanceState {
  return useSyncExternalStore(allowance.subscribe, allowance.get, allowance.get);
}
