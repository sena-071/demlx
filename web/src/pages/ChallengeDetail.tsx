import { useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { CodeBlock } from '@/components/learning/CodeBlock';
import { Button, LinkButton } from '@/components/ui/Button';
import { ErrorState } from '@/components/ui/ErrorState';
import { Icon } from '@/components/ui/Icon';
import { LevelMeter } from '@/components/ui/Badge';
import { PageLoading } from '@/components/ui/Skeleton';
import { useChallenges } from '@/hooks/useChallenges';
import { useContent } from '@/hooks/useContent';
import { usePageTitle } from '@/hooks/usePageTitle';
import { resolveCitation } from '@/services/content';
import type { CodingChallenge, ContentLibrary } from '@/types';
import NotFound from './NotFound';
import { minutesLabel } from './Challenges';

const SECTIONS = [
  ['problem', 'Problem'], ['spec', 'Specification'], ['starter', 'Starter code'], ['tests', 'Tests'],
  ['help', 'Hints'], ['edges', 'Edge cases'], ['solution', 'Solution'], ['references', 'References'],
] as const;

/** One challenge: the problem, the tests that judge it, and help that opens only when asked for. */
export default function ChallengeDetail() {
  const { challengeId = '' } = useParams();
  const { challenges, loading, error } = useChallenges();
  const { library } = useContent();
  const challenge = challenges?.challenges.find(c => c.id === challengeId);
  usePageTitle(challenge?.title ?? 'Challenge');

  if (loading) return <PageLoading />;
  if (error || !challenges) return <ErrorState error={error ?? new Error('No challenges')} />;
  if (!challenge) return <NotFound />;

  const subject = challenges.subjects.find(s => s.id === challenge.subject);

  return (
    <div className="wrap pj-page">
      <nav className="crumbs" aria-label="Breadcrumb">
        <Link to="/challenges">Challenges</Link>
        <Icon name="chevronR" />
        <span aria-current="page">{challenge.title}</span>
      </nav>

      <header className="page-head pj-head">
        <p className="spec">{subject ? `${subject.name} challenge` : 'challenge'}</p>
        <h1 className="mt-s">{challenge.title}</h1>
        <p className="lead mt-m">{challenge.summary}</p>
        <div className="pj-headfacts">
          <LevelMeter level={challenge.level} showLabel />
          <span><Icon name="clock" />{minutesLabel(challenge.minutes)} (estimate)</span>
          <span><Icon name="code" />{challenge.requires.join(', ')}</span>
        </div>
      </header>

      <div className="pj-layout">
        <aside className="pj-side" aria-label="On this challenge">
          <LinkButton to="/mentor" variant="quiet" size="sm">
            <Icon name="mentor" /> Ask the Mentor
          </LinkButton>
          <nav className="pj-toc" aria-label="On this page">
            {SECTIONS.map(([id, label]) => <a key={id} href={`#${id}`}>{label}</a>)}
          </nav>
        </aside>

        <div className="pj-main">
          <section id="problem" className="pj-sec">
            <h2>Problem</h2>
            {challenge.problem.map((p, i) => <p key={i}>{p}</p>)}
            {library ? <CourseLinks challenge={challenge} library={library} /> : null}
          </section>

          <section id="spec" className="pj-sec">
            <h2>Specification</h2>
            <h3>Input</h3>
            <p>{challenge.input}</p>
            <h3>Output</h3>
            <p>{challenge.output}</p>
            <h3>{challenge.examples.length === 1 ? 'Example' : 'Examples'}</h3>
            {challenge.examples.map((e, i) => (
              <CodeBlock key={i} code={e.call} lang="python" result={e.result} />
            ))}
          </section>

          <section id="starter" className="pj-sec">
            <h2>Starter code</h2>
            <p>Save it as <code>challenge.py</code> and write your solution in place of the placeholder.</p>
            <CodeBlock code={challenge.starter} lang="python" title="challenge.py" />
          </section>

          <section id="tests" className="pj-sec">
            <h2>Tests</h2>
            <p>
              Paste the tests below your code at the end of <code>challenge.py</code> and run{' '}
              <code>python challenge.py</code>. Your solution is right when the last line printed is{' '}
              <code>all tests passed</code>; a failing check stops with an error that says what was expected.
            </p>
            <CodeBlock code={challenge.tests} lang="python" title="tests, appended to challenge.py" />
            <p className="pj-sec-note">
              The reference solution passes these tests and the starter code fails them; both were run when the
              challenge was written.
            </p>
          </section>

          <section id="help" className="pj-sec">
            <h2>Hints</h2>
            <Hints hints={challenge.hints} />
          </section>

          <section id="edges" className="pj-sec">
            <h2>Edge cases</h2>
            <p className="pj-sec-note">The tests cover these; think about each before you run them.</p>
            <ul>{challenge.edge_cases.map((e, i) => <li key={i}>{e}</li>)}</ul>
          </section>

          <section id="solution" className="pj-sec">
            <h2>Reference solution</h2>
            <Solution challenge={challenge} />
          </section>

          <section id="references" className="pj-sec">
            <h2>References</h2>
            {library ? <References challenge={challenge} library={library} /> : null}
          </section>
        </div>
      </div>
    </div>
  );
}

function CourseLinks({ challenge, library }: { challenge: CodingChallenge; library: ContentLibrary }) {
  const courses = challenge.courses.map(id => library.courses[id]).filter(Boolean);
  if (!courses.length) return null;
  return (
    <p className="pj-courses">
      Draws on{' '}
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
        <p className="pj-sec-note">Try the problem on your own first. Hints open one at a time.</p>
      )}
      {shown < hints.length ? (
        <Button variant="quiet" size="sm" onClick={() => setShown(n => n + 1)} aria-live="polite">
          <Icon name="idea" /> Show hint {shown + 1} of {hints.length}
        </Button>
      ) : null}
    </div>
  );
}

function Solution({ challenge }: { challenge: CodingChallenge }) {
  const [open, setOpen] = useState(false);
  if (!open) {
    return (
      <div className="pj-reveal">
        <p>
          A solution that passes every test. Open it once you have an attempt of your own: comparing two
          working answers teaches far more than reading one first.
        </p>
        <Button variant="quiet" size="sm" onClick={() => setOpen(true)}>Show the reference solution</Button>
      </div>
    );
  }
  return (
    <div className="pj-solution">
      <CodeBlock code={challenge.solution} lang="python" title="solution" />
      <h3>Why it works this way</h3>
      {challenge.explanation.map((e, i) => <p key={i}>{e}</p>)}
    </div>
  );
}

function References({ challenge, library }: { challenge: CodingChallenge; library: ContentLibrary }) {
  const refs = challenge.references.map(r => resolveCitation(library, r)).filter(Boolean);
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
