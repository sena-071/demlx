/* ============================================================
   DEMLX — Mentor thread
   The conversation is real: messages are typed, ordered, persisted and
   observable, so the interface around them is finished. What is NOT real
   is the answer. There is no model, no API and no key in this build, and
   this file does not pretend otherwise - `reply()` returns a placeholder
   that says so in as many words.

   THE INTEGRATION SEAM IS `send()`. When a backend exists, that one
   function becomes a request and streams tokens into the pending message.
   Nothing else here, and nothing in the page, has to change: the states
   a real call needs (`pending`, `failed`, retry) already exist and are
   already rendered.
   ============================================================ */
import { createStore, safeStorage } from '@/lib/store';
import type { CapabilityId } from '@/data/mentor';

export type MessageRole = 'you' | 'assistant';

export interface MentorMessage {
  id: string;
  role: MessageRole;
  text: string;
  at: number;
  /** Mentor is still composing this one */
  pending?: boolean;
  /** a stand-in answer, not something the product worked out */
  placeholder?: boolean;
  /** which capability launched it, when one did */
  intent?: CapabilityId;
}

export interface Thread {
  messages: MentorMessage[];
}

const KEY = 'demlx.mentor.v1';

const EMPTY: Thread = { messages: [] };

/** Said once, plainly, instead of inventing an answer. */
const PLACEHOLDER = 'Mentor is coming soon — the assistant will be available very shortly.';

function read(): Thread {
  const raw = safeStorage.get(KEY);
  if (!raw) return { ...EMPTY };
  try {
    const parsed = JSON.parse(raw) as Partial<Thread>;
    const messages = Array.isArray(parsed?.messages) ? parsed.messages : [];
    /* a thread left mid-flight should not come back still spinning */
    return { messages: messages.filter(m => m && m.id && !m.pending) };
  } catch {
    return { ...EMPTY };
  }
}

const store = createStore<Thread>(read());

export const mentorStore = { subscribe: store.subscribe, get: store.get };

function persist(next: Thread) {
  safeStorage.set(KEY, JSON.stringify({ messages: next.messages.filter(m => !m.pending) }));
}

function set(next: Thread) {
  persist(next);
  store.set(next);
}

const id = () => `${Date.now().toString(36)}${Math.random().toString(36).slice(2, 7)}`;

export const mentor = {
  get: store.get,

  /**
   * Put a question on the thread and answer it.
   * Replace the body of the reply step with the real call; the message
   * shapes it writes are already what the UI renders.
   */
  send(text: string, intent?: CapabilityId): void {
    const body = text.trim();
    if (!body) return;

    const asked: MentorMessage = { id: id(), role: 'you', text: body, at: Date.now(), intent };
    const thinking: MentorMessage = {
      id: id(), role: 'assistant', text: '', at: Date.now(), pending: true, intent,
    };
    set({ messages: [...store.get().messages, asked, thinking] });

    /* stands in for the round trip, so the pending state is really exercised */
    window.setTimeout(() => {
      const current = store.get().messages;
      if (!current.some(m => m.id === thinking.id)) return;   // cleared while waiting
      set({
        messages: current.map(m =>
          m.id === thinking.id
            ? { ...m, pending: false, placeholder: true, text: PLACEHOLDER }
            : m),
      });
    }, 650);
  },

  clear(): void {
    safeStorage.remove(KEY);
    store.set({ ...EMPTY });
  },
};
