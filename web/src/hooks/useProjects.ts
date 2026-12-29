import { useEffect, useState, useSyncExternalStore } from 'react';
import { loadProjects, projectWork } from '@/services/projects';
import type { ProjectLibrary } from '@/types';

export interface ProjectsState {
  projects: ProjectLibrary | null;
  loading: boolean;
  error: Error | null;
}

/** The project briefs, loaded once per session. */
export function useProjects(): ProjectsState {
  const [state, setState] = useState<ProjectsState>({ projects: null, loading: true, error: null });
  useEffect(() => {
    let alive = true;
    loadProjects()
      .then(projects => { if (alive) setState({ projects, loading: false, error: null }); })
      .catch((error: Error) => { if (alive) setState({ projects: null, loading: false, error }); });
    return () => { alive = false; };
  }, []);
  return state;
}

/** The learner's work on every project, as kept on this device. */
export function useProjectWork() {
  return useSyncExternalStore(projectWork.subscribe, projectWork.get, projectWork.get);
}
