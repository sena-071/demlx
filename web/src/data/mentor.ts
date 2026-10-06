/* ============================================================
   DEMLX — Mentor capabilities
   What Mentor is for, declared in one place. The suggestion
   cards, the capability list and the intent carried on a message all
   read from here, so adding a capability is a single edit and the
   backend receives a stable `id` rather than prose.
   ============================================================ */
import type { IconName } from '@/data/icons';

export type CapabilityId =
  | 'explain'
  | 'simplify'
  | 'debug'
  | 'hint'
  | 'practice'
  | 'progress';

export interface Capability {
  id: CapabilityId;
  icon: IconName;
  /** the button face */
  label: string;
  /** one line on what it does, for the rail */
  blurb: string;
  /** what gets put in the composer when the card is used */
  prompt: string;
  /** whether it needs a lesson open to make sense */
  needsLesson?: boolean;
}

export const CAPABILITIES: Capability[] = [
  {
    id: 'explain',
    icon: 'book',
    label: 'Explain this lesson',
    blurb: 'Walk through what the current lesson is actually teaching.',
    prompt: 'Explain what this lesson is teaching, in plain language.',
    needsLesson: true,
  },
  {
    id: 'simplify',
    icon: 'simplify',
    label: 'Simplify a concept',
    blurb: 'Take something dense and say it a simpler way.',
    prompt: 'Explain this more simply: ',
  },
  {
    id: 'debug',
    icon: 'bug',
    label: 'Help me debug',
    blurb: 'Read an error and work out what it is really telling you.',
    prompt: 'My code is not working. Here is the error:\n\n',
  },
  {
    id: 'hint',
    icon: 'idea',
    label: 'Hint for an exercise',
    blurb: 'A nudge towards the answer, never the answer itself.',
    prompt: 'Give me a hint for this exercise without telling me the answer.',
  },
  {
    id: 'practice',
    icon: 'quiz',
    label: 'Practice questions',
    blurb: 'Fresh questions on what you have just covered.',
    prompt: 'Give me a few practice questions on what I just covered.',
  },
  {
    id: 'progress',
    icon: 'chart',
    label: 'Where am I?',
    blurb: 'Read your progress and suggest what to pick up next.',
    prompt: 'Look at my progress and tell me what to work on next.',
  },
];

export const CAPABILITY_BY_ID: Record<CapabilityId, Capability> =
  Object.fromEntries(CAPABILITIES.map(c => [c.id, c])) as Record<CapabilityId, Capability>;
