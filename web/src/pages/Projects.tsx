import { useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import { Button, LinkButton } from '@/components/ui/Button';
import { EmptyState } from '@/components/ui/EmptyState';
import { ErrorState } from '@/components/ui/ErrorState';
import { Icon } from '@/components/ui/Icon';
import { LevelMeter } from '@/components/ui/Badge';
import { ProgressBar } from '@/components/ui/Progress';
import { Segmented } from '@/components/ui/Segmented';
import { Select } from '@/components/ui/Select';
import { PageLoading } from '@/components/ui/Skeleton';
import { TRACKS } from '@/data/tracks';
import { useProjects, useProjectWork } from '@/hooks/useProjects';
import { usePageTitle } from '@/hooks/usePageTitle';
import { milestonesDone, projectStatus } from '@/services/projects';
import type { ProjectStatus, ProjectWork } from '@/services/projects';
import { pad2 } from '@/lib/format';
import type { Project, TrackId } from '@/types';

type TrackFilter = 'all' | TrackId;
type LevelFilter = 'all' | Project['level'];
type StatusFilter = 'all' | ProjectStatus;

const TRACK_OPTIONS = [
  { value: 'all' as const, label: 'All' },
  { value: 'data-engineering' as const, label: 'Data eng.' },
  { value: 'machine-learning' as const, label: 'ML' },
  { value: 'mlops' as const, label: 'MLOps' },
];

const LEVEL_OPTIONS = [
  { value: 'all' as const, label: 'Any level' },
  { value: 'Beginner' as const, label: 'Beginner' },
  { value: 'Intermediate' as const, label: 'Intermediate' },
  { value: 'Advanced' as const, label: 'Advanced' },
];

const STATUS_OPTIONS = [
  { value: 'all' as const, label: 'Any status' },
  { value: 'not-started' as const, label: 'Not started' },
  { value: 'in-progress' as const, label: 'In progress' },
  { value: 'complete' as const, label: 'Milestones done' },
];

export const hoursLabel = ([lo, hi]: [number, number]) => `About ${lo}–${hi} hours`;

/** Portfolio projects, filterable and grouped by track like the courses. */
export default function Projects() {
  usePageTitle('Projects');
  const { projects, loading, error } = useProjects();
  const work = useProjectWork();

  const [track, setTrack] = useState<TrackFilter>('all');
  const [level, setLevel] = useState<LevelFilter>('all');
  const [tech, setTech] = useState<string>('all');
  const [status, setStatus] = useState<StatusFilter>('all');

  const techOptions = useMemo(() => {
    const all = new Set<string>();
    projects?.projects.forEach(p => p.technologies.forEach(t => all.add(t)));
    return [{ value: 'all', label: 'Any technology' },
      ...Array.from(all).sort((a, b) => a.localeCompare(b)).map(t => ({ value: t, label: t }))];
  }, [projects]);

  const groups = useMemo(() => {
    if (!projects) return [];
    return TRACKS.map(t => {
      const all = projects.projects.filter(p => p.track === t.id);
      const shown = all.filter(p => (track === 'all' || p.track === track)
        && (level === 'all' || p.level === level)
        && (tech === 'all' || p.technologies.includes(tech))
        && (status === 'all' || projectStatus(p, work[p.id]) === status));
      return { track: t, all, shown };
    }).filter(g => g.shown.length > 0);
  }, [projects, work, track, level, tech, status]);

  if (loading) return <PageLoading />;
  if (error || !projects) return <ErrorState error={error ?? new Error('No projects')} />;

  const total = projects.projects.length;
  const found = groups.reduce((n, g) => n + g.shown.length, 0);
  const filtered = track !== 'all' || level !== 'all' || tech !== 'all' || status !== 'all';
  const clear = () => { setTrack('all'); setLevel('all'); setTech('all'); setStatus('all'); };

  return (
    <div className="wrap">
      <header className="page-head">
        <p className="spec">portfolio work</p>
        <h1 className="mt-s">Projects</h1>
        <p className="lead mt-m">
          End-to-end projects that turn what the courses teach into work you can show. Each has a
          brief, a dataset, milestones, starter files, a rubric and a reference solution you can
          compare against once you have tried.
        </p>
      </header>

      <div className="filters pj-filters">
        <Segmented options={TRACK_OPTIONS} value={track} onChange={setTrack} label="Track" />
        <Select id="pj-level" label="Level" options={LEVEL_OPTIONS} value={level} onChange={setLevel} />
        <Select id="pj-tech" label="Technology" options={techOptions} value={tech} onChange={setTech} />
        <Select id="pj-status" label="Status" options={STATUS_OPTIONS} value={status} onChange={setStatus} />
        <span className="spec pj-count">{filtered ? `${found} of ${total} projects` : `${total} projects`}</span>
      </div>

      {groups.length ? groups.map(group => (
        <section className="ct-sec" key={group.track.id} aria-labelledby={`pj-${group.track.id}`}>
          <header className="ct-head">
            <span className="track-mark" aria-hidden="true">{pad2(TRACKS.indexOf(group.track) + 1)}</span>
            <div className="ct-id">
              <h2 id={`pj-${group.track.id}`}>{group.track.name}</h2>
              <p className="ct-blurb">{group.track.blurb}</p>
            </div>
            <span className="spec ct-count">
              {group.all.length} {group.all.length === 1 ? 'project' : 'projects'}
            </span>
          </header>
          <div className="pj-grid">
            {group.shown.map(p => <ProjectCard key={p.id} project={p} work={work[p.id]} />)}
          </div>
        </section>
      )) : (
        <div className="section-tight">
          <EmptyState
            icon="search"
            title="No project matches those filters."
            action={<Button variant="quiet" size="sm" onClick={clear}>Clear filters</Button>}
          >
            Clear a filter or two to see more of the list.
          </EmptyState>
        </div>
      )}

      <p className="pj-note">
        Durations are estimates for a learner who has finished the prerequisite courses. Milestone ticks
        and notes are kept on this device; nothing here is graded.
      </p>
    </div>
  );
}

function ProjectCard({ project, work }: { project: Project; work: ProjectWork | undefined }) {
  const status = projectStatus(project, work);
  const done = milestonesDone(project, work);
  const total = project.milestones.length;
  const action = status === 'not-started' ? 'Start' : status === 'complete' ? 'Review' : 'Continue';

  return (
    <article className={`pj-card is-${status}`}>
      <div className="pj-meta">
        <LevelMeter level={project.level} showLabel />
        <span className="pj-hours"><Icon name="clock" />{hoursLabel(project.estimate_hours)}<span className="sr-only"> (estimate)</span></span>
      </div>
      <h3 className="pj-title"><Link to={`/projects/${project.id}`}>{project.title}</Link></h3>
      <p className="pj-summary">{project.summary}</p>
      <dl className="pj-facts">
        <div><dt>Skills</dt><dd>{project.skills.slice(0, 4).join(', ')}</dd></div>
        <div><dt>Tools</dt><dd>{project.technologies.join(', ')}</dd></div>
        <div><dt>Before you start</dt><dd>{project.prerequisites[0]}</dd></div>
      </dl>
      <div className="pj-foot">
        {status === 'not-started' ? (
          <span className="pj-progress-text">{total} milestones</span>
        ) : (
          <div className="pj-progress">
            <ProgressBar value={done / total} />
            <span className="pj-progress-text">{done} of {total} milestones</span>
          </div>
        )}
        <LinkButton to={`/projects/${project.id}`} size="sm" variant={status === 'in-progress' ? 'primary' : 'quiet'}
          aria-label={`${action}: ${project.title}`}>
          {action}
        </LinkButton>
      </div>
    </article>
  );
}
