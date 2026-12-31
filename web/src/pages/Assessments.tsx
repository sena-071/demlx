import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Badge } from '@/components/ui/Badge';
import { LinkButton } from '@/components/ui/Button';
import { ErrorState } from '@/components/ui/ErrorState';
import { Icon } from '@/components/ui/Icon';
import { PageLoading } from '@/components/ui/Skeleton';
import { ProgressRing } from '@/components/ui/Progress';
import { Reveal } from '@/components/ui/Reveal';
import { ASSESSED_TRACKS, ASSESSMENT_UNLOCK_PCT, TRACKS } from '@/data/tracks';
import { useContent } from '@/hooks/useContent';
import { usePageTitle } from '@/hooks/usePageTitle';
import { useProgress } from '@/hooks/useProgress';
import { loadAssessments } from '@/services/challenges';
import { trackProgress } from '@/services/progress';
import { pad2 } from '@/lib/format';
import type { AssessmentLibrary, ContentLibrary } from '@/types';

function Cell({ value, label }: { value: string | number; label: string }) {
  return (
    <div className="assess-cell">
      <span className="v">{value}</span>
      <span className="k">{label}</span>
    </div>
  );
}

/** One assessment per track, unlocked by progress through that track. */
export default function Assessments() {
  usePageTitle('Assessments');
  const { library, loading, error } = useContent();
  const profile = useProgress();

  if (loading) return <PageLoading />;
  if (error || !library) return <ErrorState error={error ?? new Error('No content')} />;

  return (
    <div className="wrap">
      <header className="page-head">
        <p className="spec">track finals</p>
        <h1 className="mt-s">Assessments</h1>
        <p className="lead mt-m">
          One assessment per track. Longer than a quiz, drawn from every module in the track, and worth
          sitting once you have covered the ground.
        </p>
      </header>

      <div className="assess-grid">
        {ASSESSED_TRACKS.map((track, i) => {
          const t = trackProgress(profile, library, track.name);
          const ready = t.pct >= ASSESSMENT_UNLOCK_PCT;
          const result = profile.quizzes[`assessment:${track.id}`];
          const pool = Object.values(library.quizzes)
            .filter(q => q.stage === track.name)
            .reduce((n, q) => n + q.questions.length, 0);
          const questions = Math.min(12, pool);
          const state = result ? 'is-sat' : ready ? 'is-ready' : 'is-locked';

          return (
            <Reveal as="article" key={track.id} className={`assess-card ${state}`}>
              <div className="assess-top">
                <span className="track-mark" aria-hidden="true">{pad2(i + 1)}</span>
                <div className="assess-id">
                  <p className="spec">track assessment</p>
                  <h2>{track.name}</h2>
                </div>
                {result
                  ? <Badge tone="red">best {result.pct}%</Badge>
                  : ready
                    ? <Badge>ready</Badge>
                    : <Badge><Icon name="lock" /> locked</Badge>}
              </div>

              <p className="assess-blurb">{track.blurb}</p>

              <div className="assess-gauge">
                <ProgressRing pct={t.pct} size={88} label={ready ? 'of the track' : 'covered'} />
                <div className="assess-meta">
                  <Cell value={questions} label="questions drawn" />
                  <Cell value={`${t.complete}/${t.count}`} label="courses finished" />
                  {/* only true while shut; stale once the track has opened it */}
                  {ready ? null : <Cell value={`${ASSESSMENT_UNLOCK_PCT}%`} label="unlocks at" />}
                </div>
              </div>

              <div className="assess-actions">
                {ready ? (
                  <>
                    <LinkButton to={`/assessments/${track.id}`}>
                      {result ? 'Retake assessment' : 'Start assessment'} <Icon name="arrow" className="arr" />
                    </LinkButton>
                    <LinkButton to="/path" variant="ghost">Review the track</LinkButton>
                  </>
                ) : (
                  <LinkButton to="/path" className="assess-go">
                    <Icon name="path" />
                    Continue the track <Icon name="arrow" className="arr" />
                  </LinkButton>
                )}
              </div>
            </Reveal>
          );
        })}
      </div>

      {TRACKS.filter(t => !t.assessment).map(track => (
        <p className="assess-later" key={track.id}>
          {track.name} has a quiz at the end of every module. A final assessment for the track is not
          available yet.
        </p>
      ))}

      <section className="section-tight">
        <div className="rules">
          <div className="rule-item">
            <span className="rule-v">60%</span>
            <b>Pass mark</b>
            <p>Below that the attempt is recorded and you can sit it again.</p>
          </div>
          <div className="rule-item">
            <span className="rule-v">All modules</span>
            <b>Question pool</b>
            <p>Questions are pulled from every quiz in the track, so nothing is memorised in order.</p>
          </div>
          <div className="rule-item">
            <span className="rule-v">Best kept</span>
            <b>Attempts</b>
            <p>Unlimited in this preview. Your highest result is the one kept on your profile.</p>
          </div>
        </div>
      </section>

      <CourseAssessments library={library} />
    </div>
  );
}

/** One assessment per course: a knowledge check and a practical task, reviewed against one rubric. */
function CourseAssessments({ library }: { library: ContentLibrary }) {
  const [data, setData] = useState<AssessmentLibrary | null>(null);
  const [failed, setFailed] = useState(false);
  useEffect(() => {
    let alive = true;
    loadAssessments().then(d => { if (alive) setData(d); }).catch(() => { if (alive) setFailed(true); });
    return () => { alive = false; };
  }, []);

  if (failed) return <p className="assess-later">The course assessments could not be loaded. Reload the page to try again.</p>;
  if (!data) return null;
  const byCourse = new Map(data.courses.map(c => [c.course, c]));
  const [knowledge, practical, review] = data.completion;

  return (
    <section className="section-tight" aria-labelledby="course-assessments">
      <h2 id="course-assessments">Course assessments</h2>
      <p className="lead mt-s">
        Every course also has its own assessment: a knowledge check and a practical task. Neither is timed, and
        neither changes how certificates are issued; they are your evidence that the skills are really yours.
      </p>
      <div className="rules mt-m">
        <div className="rule-item"><span className="rule-v">{data.pass_mark}%</span><b>Knowledge check</b><p>{knowledge}</p></div>
        <div className="rule-item"><span className="rule-v">Tests pass</span><b>Practical task</b><p>{practical}</p></div>
        <div className="rule-item"><span className="rule-v">{data.pass_mark} points</span><b>Self-review</b><p>{review}</p></div>
      </div>

      <h3 className="mt-m">The rubric for practical work</h3>
      <div className="table-wrap" role="region" tabIndex={0} aria-label="Rubric for practical work">
        <table className="ltable pj-rubric">
          <thead><tr><th>Criterion</th><th>Weight</th><th>Strong</th><th>Developing</th></tr></thead>
          <tbody>
            {data.rubric.map(r => (
              <tr key={r.criterion}><td><b>{r.criterion}</b></td><td>{r.weight}%</td><td>{r.strong}</td><td>{r.developing}</td></tr>
            ))}
          </tbody>
        </table>
      </div>

      {data.tracks.map(track => (
        <div key={track.track} className="mt-m">
          <h3>{track.name}</h3>
          <div className="table-wrap" role="region" tabIndex={0} aria-label={`${track.name} course assessments`}>
            <table className="ltable">
              <thead><tr><th>Course</th><th>Knowledge check</th><th>Practical tasks</th></tr></thead>
              <tbody>
                {track.courses.map(id => byCourse.get(id)).map(a => a ? (
                  <tr key={a.course}>
                    <td><Link to={`/courses/${a.course}`}>{a.title}</Link></td>
                    <td>
                      {a.knowledge.kind === 'final'
                        ? <Link to={`/quizzes/${a.knowledge.quizzes[0]}`}>{library.quizzes[a.knowledge.quizzes[0]]?.title ?? 'Final quiz'}</Link>
                        : <Link to={`/courses/${a.course}`}>All {a.knowledge.quizzes.length} module quizzes</Link>}
                    </td>
                    <td>
                      {[...a.challenges.map(id => ({ to: `/challenges/${id}`, id })), ...a.projects.map(id => ({ to: `/projects/${id}`, id }))]
                        .map((x, i) => <span key={x.id}>{i ? ', ' : null}<Link to={x.to}>{x.id.replace(/-/g, ' ')}</Link></span>)}
                    </td>
                  </tr>
                ) : null)}
              </tbody>
            </table>
          </div>
          <p className="pj-sec-note">
            Track project: <Link to={`/projects/${track.project}`}>{track.project.replace(/-/g, ' ')}</Link>.
            {track.final ? ' The track final above completes the track assessment.' : ' A track final is not available yet.'}
          </p>
        </div>
      ))}
    </section>
  );
}
