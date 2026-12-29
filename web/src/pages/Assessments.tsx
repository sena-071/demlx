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
import { trackProgress } from '@/services/progress';
import { pad2 } from '@/lib/format';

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
    </div>
  );
}
