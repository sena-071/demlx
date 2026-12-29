import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { CodeBlock } from '@/components/learning/CodeBlock';
import { Button, LinkButton } from '@/components/ui/Button';
import { ErrorState } from '@/components/ui/ErrorState';
import { Icon } from '@/components/ui/Icon';
import { LevelMeter } from '@/components/ui/Badge';
import { ProgressBar } from '@/components/ui/Progress';
import { PageLoading } from '@/components/ui/Skeleton';
import { trackByIdOf } from '@/data/tracks';
import { useContent } from '@/hooks/useContent';
import { usePageTitle } from '@/hooks/usePageTitle';
import { useProjects, useProjectWork } from '@/hooks/useProjects';
import { resolveCitation } from '@/services/content';
import { milestonesDone, projectWork, SUBMISSION_MAX } from '@/services/projects';
import { fullDate } from '@/lib/format';
import type { ContentLibrary, Project } from '@/types';
import NotFound from './NotFound';
import { hoursLabel } from './Projects';

const SECTIONS = [
  ['brief', 'Brief'], ['data', 'Data'], ['setup', 'Setup'], ['milestones', 'Milestones'],
  ['starter', 'Starter files'], ['deliver', 'Deliverables'], ['rubric', 'Rubric'], ['help', 'Hints'],
  ['solution', 'Solution'], ['write-up', 'Your write-up'], ['references', 'References'],
] as const;

/** One project: the brief, the work, and the learner's own notes. */
export default function ProjectDetail() {
  const { projectId = '' } = useParams();
  const { projects, loading, error } = useProjects();
  const { library } = useContent();
  const all = useProjectWork();
  const project = projects?.projects.find(p => p.id === projectId);
  usePageTitle(project?.title ?? 'Project');

  if (loading) return <PageLoading />;
  if (error || !projects) return <ErrorState error={error ?? new Error('No projects')} />;
  if (!project) return <NotFound />;

  const work = all[project.id];
  const done = milestonesDone(project, work);
  const total = project.milestones.length;
  const track = trackByIdOf(project.track);

  return (
    <div className="wrap pj-page">
      <nav className="crumbs" aria-label="Breadcrumb">
        <Link to="/projects">Projects</Link>
        <Icon name="chevronR" />
        <span aria-current="page">{project.title}</span>
      </nav>

      <header className="page-head pj-head">
        <p className="spec">{track ? `${track.name} project` : 'project'}</p>
        <h1 className="mt-s">{project.title}</h1>
        <p className="lead mt-m">{project.summary}</p>
        <div className="pj-headfacts">
          <LevelMeter level={project.level} showLabel />
          <span><Icon name="clock" />{hoursLabel(project.estimate_hours)} (estimate)</span>
          <span><Icon name="code" />{project.technologies.join(', ')}</span>
        </div>
      </header>

      <div className="pj-layout">
        <aside className="pj-side" aria-label="Your progress on this project">
          <div className="pj-status">
            <p className="pj-status-head">
              {work ? `${done} of ${total} milestones done` : 'Not started yet'}
            </p>
            <ProgressBar value={total ? done / total : 0} />
            {work ? (
              <p className="pj-status-note">Started {fullDate(work.started)}. Ticks and notes are saved on this device.</p>
            ) : (
              <Button size="sm" onClick={() => projectWork.start(project.id)}>Start project</Button>
            )}
          </div>
          <LinkButton to="/mentor" variant="quiet" size="sm">
            <Icon name="mentor" /> Ask the Mentor
          </LinkButton>
          <nav className="pj-toc" aria-label="On this page">
            {SECTIONS.map(([id, label]) => <a key={id} href={`#${id}`}>{label}</a>)}
          </nav>
        </aside>

        <div className="pj-main">
          <section id="brief" className="pj-sec">
            <h2>Brief</h2>
            {project.problem.map((p, i) => <p key={i}>{p}</p>)}
            <h3>What you will be able to do</h3>
            <ul>{project.objectives.map((o, i) => <li key={i}>{o}</li>)}</ul>
            <h3>Before you start</h3>
            <ul>{project.prerequisites.map((p, i) => <li key={i}>{p}</li>)}</ul>
            {library ? <CourseLinks project={project} library={library} /> : null}
          </section>

          <section id="data" className="pj-sec">
            <h2>Data</h2>
            <p><b>{project.dataset.name}.</b> {project.dataset.description}</p>
            <p className="pj-origin">
              {project.dataset.synthetic ? 'Synthetic data: ' : 'Source: '}{project.dataset.origin}
            </p>
            <div className="table-wrap" role="region" tabIndex={0} aria-label="Dataset columns">
              <table className="ltable">
                <thead><tr><th>Column</th><th>Type</th><th>Meaning</th></tr></thead>
                <tbody>
                  {project.dataset.columns.map(([name, type, meaning]) => (
                    <tr key={name}><td><code>{name}</code></td><td>{type}</td><td>{meaning}</td></tr>
                  ))}
                </tbody>
              </table>
            </div>
            {project.dataset.generator ? (
              <>
                <p>Generate the file with this script, so everyone works from the same rows:</p>
                <CodeBlock code={project.dataset.generator.code} lang="python" title={project.dataset.generator.path} />
              </>
            ) : null}
          </section>

          <section id="setup" className="pj-sec">
            <h2>Setup</h2>
            <ol className="pj-steps">{project.setup.steps.map((s, i) => <li key={i}>{s}</li>)}</ol>
            <p>Pinned versions, checked when this project was written:</p>
            <CodeBlock code={project.setup.requirements} lang="text" title="requirements.txt" />
          </section>

          <section id="milestones" className="pj-sec">
            <h2>Milestones</h2>
            <p className="pj-sec-note">Tick a milestone when its last line is true. The ticks stay on this device.</p>
            <ol className="pj-milestones">
              {project.milestones.map((m, i) => {
                const at = work?.milestones[m.id];
                return (
                  <li key={m.id} className={`pj-ms${at ? ' is-done' : ''}`}>
                    <label className="pj-ms-check">
                      <input type="checkbox" checked={Boolean(at)} onChange={() => projectWork.toggleMilestone(project.id, m.id)} />
                      <span className="pj-ms-title">
                        <span className="pj-ms-no" aria-hidden="true">{i + 1}</span>
                        {m.title}
                      </span>
                    </label>
                    <p className="pj-ms-goal">{m.goal}</p>
                    <ul>{m.steps.map((s, j) => <li key={j}>{s}</li>)}</ul>
                    <p className="pj-ms-done"><b>Done when:</b> {m.done_when}</p>
                  </li>
                );
              })}
            </ol>
          </section>

          <section id="starter" className="pj-sec">
            <h2>Starter files</h2>
            {project.starter.map(f => (
              <div className="pj-file" key={f.path}>
                {f.note ? <p className="pj-file-note">{f.note}</p> : null}
                <CodeBlock code={f.code} lang={langOf(f.path)} title={f.path} />
              </div>
            ))}
          </section>

          <section id="deliver" className="pj-sec">
            <h2>Deliverables</h2>
            <ul>{project.deliverables.map((d, i) => <li key={i}>{d}</li>)}</ul>
            <h3>How to check your work</h3>
            <ul>{project.validation.map((v, i) => <li key={i}>{v}</li>)}</ul>
          </section>

          <section id="rubric" className="pj-sec">
            <h2>Rubric</h2>
            <p className="pj-sec-note">Use it to review your own work, or ask someone to review it with you. Nothing here is graded automatically.</p>
            <div className="table-wrap" role="region" tabIndex={0} aria-label="Rubric">
              <table className="ltable pj-rubric">
                <thead><tr><th>Criterion</th><th>Weight</th><th>Strong</th><th>Developing</th></tr></thead>
                <tbody>
                  {project.rubric.map(r => (
                    <tr key={r.criterion}><td><b>{r.criterion}</b></td><td>{r.weight}%</td><td>{r.strong}</td><td>{r.developing}</td></tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>

          <section id="help" className="pj-sec">
            <h2>Hints</h2>
            <Hints hints={project.hints} />
            <h3>Common mistakes</h3>
            <ul>{project.mistakes.map((m, i) => <li key={i}>{m}</li>)}</ul>
          </section>

          <section id="solution" className="pj-sec">
            <h2>Reference solution</h2>
            <Solution project={project} />
          </section>

          <section id="write-up" className="pj-sec">
            <h2>Your write-up</h2>
            <h3>Reflect</h3>
            <ul>{project.reflection.map((r, i) => <li key={i}>{r}</li>)}</ul>
            <h3>For your portfolio</h3>
            <ul>{project.portfolio.map((p, i) => <li key={i}>{p}</li>)}</ul>
            <WriteUp project={project} notes={work?.notes ?? ''} />
          </section>

          <section id="references" className="pj-sec">
            <h2>References</h2>
            {library ? <References project={project} library={library} /> : null}
          </section>
        </div>
      </div>
    </div>
  );
}

const langOf = (path: string): string =>
  path.endsWith('.py') ? 'python' : path.endsWith('.sql') ? 'sql' : path.endsWith('.json') ? 'json'
    : path.endsWith('.yml') || path.endsWith('.yaml') ? 'yaml' : path.endsWith('.md') ? 'markdown' : 'text';

function CourseLinks({ project, library }: { project: Project; library: ContentLibrary }) {
  const courses = project.courses.map(id => library.courses[id]).filter(Boolean);
  if (!courses.length) return null;
  return (
    <p className="pj-courses">
      Builds on{' '}
      {courses.map((c, i) => (
        <span key={c.id}>
          {i ? (i === courses.length - 1 ? ' and ' : ', ') : null}
          <Link to={`/courses/${c.id}`}>{c.title}</Link>
        </span>
      ))}.
    </p>
  );
}

/** Hints come one at a time, so the learner takes only as much help as they need. */
function Hints({ hints }: { hints: string[] }) {
  const [shown, setShown] = useState(0);
  return (
    <div className="pj-hints">
      {shown ? <ol>{hints.slice(0, shown).map((h, i) => <li key={i}>{h}</li>)}</ol> : (
        <p className="pj-sec-note">Try each milestone on your own first. Hints open one at a time.</p>
      )}
      {shown < hints.length ? (
        <Button variant="quiet" size="sm" onClick={() => setShown(n => n + 1)} aria-live="polite">
          <Icon name="idea" /> Show hint {shown + 1} of {hints.length}
        </Button>
      ) : null}
    </div>
  );
}

function Solution({ project }: { project: Project }) {
  const [open, setOpen] = useState(false);
  if (!open) {
    return (
      <div className="pj-reveal">
        <p>
          A complete solution, run and checked when this project was written. Compare it with your own
          once you have a working attempt: reading it first teaches much less than struggling with it.
        </p>
        <Button variant="quiet" size="sm" onClick={() => setOpen(true)}>Show the reference solution</Button>
      </div>
    );
  }
  return (
    <div className="pj-solution">
      <p>{project.solution.overview}</p>
      {project.solution.files.map(f => (
        <div className="pj-file" key={f.path}>
          {f.note ? <p className="pj-file-note">{f.note}</p> : null}
          <CodeBlock code={f.code} lang={langOf(f.path)} title={f.path} />
        </div>
      ))}
      <h3>Why it works this way</h3>
      {project.solution.explanation.map((e, i) => <p key={i}>{e}</p>)}
    </div>
  );
}

/** The learner's write-up, kept on this device. Nothing here is submitted or graded. */
function WriteUp({ project, notes }: { project: Project; notes: string }) {
  const [text, setText] = useState(notes);
  const [savedAt, setSavedAt] = useState<string | null>(null);

  /* save to this device shortly after typing stops */
  useEffect(() => {
    if (text === notes) return;
    const t = window.setTimeout(() => {
      projectWork.saveNotes(project.id, text);
      setSavedAt(new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }));
    }, 600);
    return () => window.clearTimeout(t);
  }, [text, notes, project.id]);

  return (
    <div className="pj-writeup">
      <label className="pj-writeup-label" htmlFor="pj-notes">
        Notes and draft write-up
      </label>
      <textarea
        id="pj-notes"
        className="input pj-notes"
        rows={8}
        maxLength={SUBMISSION_MAX}
        value={text}
        onChange={e => setText(e.target.value)}
        placeholder="What you built, what you measured, what you would do next."
      />
      <p className="pj-writeup-meta" aria-live="polite">
        {savedAt ? `Saved on this device at ${savedAt}. ` : 'Saved on this device as you type. '}
        {text.length.toLocaleString()} / {SUBMISSION_MAX.toLocaleString()} characters
      </p>
      <p className="pj-sec-note">
        This is not a submission and it is not graded. Keep the final write-up in your project's README:
        that is what reviewers and employers will read.
      </p>
    </div>
  );
}

function References({ project, library }: { project: Project; library: ContentLibrary }) {
  const refs = project.references.map(r => resolveCitation(library, r)).filter(Boolean);
  return (
    <ul className="pj-refs">
      {refs.map(src => src ? (
        <li key={`${src.id}-${src.locator ?? ''}`}>
          <a href={src.url} target="_blank" rel="noopener noreferrer">{src.title}</a>
          <span className="pj-ref-meta">{src.org}{src.locator ? `, ${src.locator}` : ''}</span>
        </li>
      ) : null)}
    </ul>
  );
}
