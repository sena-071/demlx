import type { IconName } from '@/data/icons';
import type { Track, TrackId } from '@/types';

/* A track assessment opens part-way through the track, not at the end:
   enough ground has been covered by then for the questions to be fair. */
export const ASSESSMENT_UNLOCK_PCT = 25;

export const TRACKS: Track[] = [
  {
    id: 'data-engineering',
    name: 'Data Engineering',
    blurb: 'Move data from messy sources into clean, tested tables that other people can trust.',
  },
  {
    id: 'machine-learning',
    name: 'Machine Learning',
    blurb: 'Turn those tables into models that predict, and learn how to judge whether they are any good.',
  },
];

/* The glyph that stands for a track wherever one is named: the store
   for data engineering, the model for machine learning.

   Both repeat a COURSE_ICON from inside their own track, because every
   icon that reads as "this discipline" is already spoken for by one of
   its courses. The repeat is tolerable here — the track glyph is small
   and muted in a footer rule, not a card — and these two are the ones a
   learner recognises without reading the label. */
export const TRACK_ICON: Record<TrackId, IconName> = {
  'data-engineering': 'database',
  'machine-learning': 'brain',
};

export const trackIdOf = (stage: string): TrackId =>
  stage === 'Machine Learning' ? 'machine-learning' : 'data-engineering';

export const trackByIdOf = (id: string): Track | undefined => TRACKS.find(t => t.id === id);
