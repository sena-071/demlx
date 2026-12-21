/** Built from public/data by the plugin in vite.config.ts. */
declare module 'virtual:demlx-catalogue' {
  import type { Difficulty, TrackName } from '@/types';

  export interface OutlineModule {
    title: string;
    lessons: string[];
    /** whether the module closes with a quiz; a few do not */
    quiz: boolean;
  }

  export interface OutlineCourse {
    id: string;
    title: string;
    track: TrackName;
    level: Difficulty;
    modules: OutlineModule[];
  }

  export const outline: OutlineCourse[];
  export const counts: {
    courses: number;
    modules: number;
    lessons: number;
    exercises: number;
    questions: number;
  };
}
