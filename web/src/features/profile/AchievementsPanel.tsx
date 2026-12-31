import { Card } from '@/components/ui/Card';
import { Icon } from '@/components/ui/Icon';
import { ProgressBar } from '@/components/ui/Progress';
import { FALLBACK_TIER, TIER_META } from '@/data/tiers';
import { XP } from '@/services/progress';
import type { Profile, TierState } from '@/types';

/** One rank: its glyph, its name and the XP it asks for. */
function AchievementCard({ name, min, xp, current }: {
  name: string;
  min: number;
  xp: number;
  current: boolean;
}) {
  const meta = TIER_META[name.toLowerCase()] ?? FALLBACK_TIER;
  const unlocked = xp >= min;
  const state = current ? 'unlocked here' : unlocked ? 'unlocked' : 'locked';

  return (
    <article className={`achv ${state}`}>
      {/* every rank wears its own emblem, reached or not. Locked is said
          by the dimming and by the XP still to go, not by a padlock. */}
      <span className="achv-glyph">
        <Icon name={meta.icon} />
      </span>
      <b>{name}</b>
      <span className="achv-xp">{min.toLocaleString('en-GB')} XP</span>
    </article>
  );
}

/**
 * The ranks, as a ladder rather than a list: where the learner stands,
 * how far the next one is, and what every rank actually means.
 */
export function AchievementsPanel({ profile, tier }: { profile: Profile; tier: TierState }) {
  const meta = TIER_META[tier.current.name.toLowerCase()] ?? FALLBACK_TIER;
  const fill = tier.next
    ? Math.min(1, (profile.xp - tier.current.min) / (tier.next.min - tier.current.min))
    : 1;
  const earned = tier.tiers.filter(t => profile.xp >= t.min).length;

  return (
    <>
      <Card className="rank">
        <span className="rank-glyph"><Icon name={meta.icon} /></span>

        <div className="rank-body">
          <p className="spec">your rank</p>
          <h3 className="mt-s">{tier.current.name}</h3>
          <p className="rank-note">{meta.note}</p>
          <ProgressBar className="mt-m" value={fill} />
          <p className="spec mt-s">
            {tier.next
              ? `${tier.toNext} XP to ${tier.next.name} · ${earned} of ${tier.tiers.length} ranks earned`
              : `Every rank earned. ${profile.xp} XP.`}
          </p>
        </div>

        <div className="rank-xp">
          <b>{profile.xp}</b>
          <span className="spec">xp earned</span>
        </div>
      </Card>

      <div className="achv-grid mt-l">
        {tier.tiers.map(t => (
          <AchievementCard
            key={t.key}
            name={t.name}
            min={t.min}
            xp={profile.xp}
            current={t.key === tier.current.key}
          />
        ))}
      </div>

      <Card className="mt-l">
        <h3>How XP adds up</h3>
        <p className="small muted mt-s">
          Ranks are graded on everything you earn, not lessons alone.
        </p>
        <div className="xp-key mt-m">
          <span>finish a lesson <b>+{XP.lesson}</b></span>
          <span>solve an exercise <b>+{XP.exercise}</b></span>
          <span>pass a quiz <b>+{XP.quiz}</b></span>
          <span>win a challenge <b>+{XP.challenge}</b></span>
          <span>join an event <b>+{XP.event}</b></span>
        </div>
        <p className="spec mt-m">ranked challenges and events open with a later release; practice challenges earn no XP</p>
      </Card>
    </>
  );
}
