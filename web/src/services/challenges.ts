/* ============================================================
   DEMLX — challenges
   The challenge briefs come from public/data/challenges.json. They are
   self-checked: the learner runs the published tests on their own
   machine. Nothing is submitted, scored or ranked here, and the page
   says so. Ranked challenges checked on the server belong to the
   backend (docs/part03-backend-handoff.md).
   ============================================================ */
import type { AssessmentLibrary, ChallengeLibrary } from '@/types';
import { getJson, staticUrl } from './api';

let libraryPromise: Promise<ChallengeLibrary> | null = null;

export function loadChallenges(): Promise<ChallengeLibrary> {
  if (!libraryPromise) {
    libraryPromise = getJson<ChallengeLibrary>(staticUrl('challenges.json'));
    libraryPromise.catch(() => { libraryPromise = null; });
  }
  return libraryPromise;
}

let assessmentsPromise: Promise<AssessmentLibrary> | null = null;

/** The course and track assessment layer (public/data/assessments.json). */
export function loadAssessments(): Promise<AssessmentLibrary> {
  if (!assessmentsPromise) {
    assessmentsPromise = getJson<AssessmentLibrary>(staticUrl('assessments.json'));
    assessmentsPromise.catch(() => { assessmentsPromise = null; });
  }
  return assessmentsPromise;
}
