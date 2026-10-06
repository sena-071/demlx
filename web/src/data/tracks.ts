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

export const trackIdOf = (stage: string): TrackId =>
  stage === 'Machine Learning' ? 'machine-learning' : 'data-engineering';

export const trackByIdOf = (id: string): Track | undefined => TRACKS.find(t => t.id === id);
