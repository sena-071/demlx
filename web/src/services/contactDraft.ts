/* ============================================================
   DEMLX — a plan's question, handed to the contact form
   Sign-up and payment are not open, so each plan's button in the pricing
   section takes the visitor to the contact form and offers a first line
   for the message ("I would like to start with the Free plan…").

   The form takes it only while its message field is empty: whatever a
   visitor has written is never replaced, the field stays editable, and
   nothing is sent - sending is the visitor's own action, through the
   form's own checks (Turnstile included). Each request carries a number,
   so a form that mounts later does not pick up an old one.
   ============================================================ */
import { createStore } from '@/lib/store';

export interface DraftRequest {
  text: string;
  seq: number;
}

const store = createStore<DraftRequest | null>(null);
let seq = 0;

export const contactDraft = {
  subscribe: store.subscribe,
  get: store.get,
  /** Offer `text` as the message's first draft. */
  offer(text: string): void {
    seq += 1;
    store.set({ text, seq });
  },
};

/** Glides to the contact section and moves focus to its heading, so the
    keyboard and screen readers arrive where the eye does. Under reduced
    motion it jumps. */
export function goToContact(): void {
  const section = document.getElementById('contact');
  if (!section) return;
  const still = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  section.scrollIntoView({ behavior: still ? 'auto' : 'smooth', block: 'start' });
  section.querySelector<HTMLElement>('#contact-head')?.focus({ preventScroll: true });
}
