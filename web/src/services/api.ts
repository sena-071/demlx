/* ============================================================
   DEMLX — API boundary
   PHASE NOTE: there is no backend yet. Every read in this build comes
   from the static JSON in /public/data and every write is kept in the
   browser. This module is the single place that changes when the API
   lands, so no component has to be rewritten.

   Planned shape (FastAPI + PostgreSQL):
     GET  /courses                  -> Course[]
     GET  /courses/:id/curriculum   -> Curriculum
     GET  /lessons/:id              -> Lesson
     GET  /quizzes                  -> Quiz[]
     POST /quizzes/:id/submit       -> QuizResult
     GET  /assessments              -> Assessment[]
     GET  /progress                 -> Profile
     POST /progress                 -> Profile
     GET  /profile                  -> Session & Profile
     GET  /leaderboard              -> BoardEntry[]
   ============================================================ */

/** Base URL for the future API. Empty means "use the static files". */
export const API_BASE: string = import.meta.env.VITE_API_BASE ?? '';

export const isApiEnabled = (): boolean => API_BASE.length > 0;

export class ApiError extends Error {
  constructor(message: string, readonly status?: number) {
    super(message);
    this.name = 'ApiError';
  }
}

/** Fetch JSON and fail loudly, so callers can show a real error state. */
export async function getJson<T>(url: string, init?: RequestInit): Promise<T> {
  let res: Response;
  try {
    res = await fetch(url, init);
  } catch (cause) {
    throw new ApiError(`Network request failed: ${url}`);
  }
  if (!res.ok) throw new ApiError(`${url} responded ${res.status}`, res.status);
  return (await res.json()) as T;
}

/** Where the static content lives while the API does not exist. */
export const staticUrl = (file: string): string => `${import.meta.env.BASE_URL}data/${file}`;
