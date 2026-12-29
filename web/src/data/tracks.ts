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
    assessment: true,
    certificate: true,
  },
  {
    id: 'machine-learning',
    name: 'Machine Learning',
    blurb: 'Turn those tables into models that predict, and learn how to judge whether they are any good.',
    assessment: true,
    certificate: true,
  },
  /* The newest track. Its course is served from mlops.json until the
     server registers it (docs/part03-backend-handoff.md), so it has no
     final assessment and issues no certificate yet: the flags say so
     instead of every page assuming two tracks. */
  {
    id: 'mlops',
    name: 'MLOps',
    blurb: 'Take a trained model the rest of the way: reproducible, tested, deployed, monitored and safe to replace.',
    assessment: false,
    certificate: false,
  },
];

/** Tracks the server can assess, and those it certifies. */
export const ASSESSED_TRACKS = TRACKS.filter(t => t.assessment);
export const CERTIFIED_TRACKS = TRACKS.filter(t => t.certificate);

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
  mlops: 'launch',
};

export const trackIdOf = (stage: string): TrackId =>
  stage === 'MLOps' ? 'mlops' : stage === 'Machine Learning' ? 'machine-learning' : 'data-engineering';

export const trackByIdOf = (id: string): Track | undefined => TRACKS.find(t => t.id === id);
