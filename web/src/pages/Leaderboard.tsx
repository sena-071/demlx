import { useEffect, useState } from 'react';
import { Icon } from '@/components/ui/Icon';
import { usePageTitle } from '@/hooks/usePageTitle';
import { useCountUp } from '@/hooks/useCountUp';
import { useProgress } from '@/hooks/useProgress';
import { BOARD_IS_SAMPLE, loadBoard } from '@/services/leaderboard';
import { usePreferences } from '@/hooks/usePreferences';
import { tierOf } from '@/services/progress';
import { initials, pad2, shortMonth } from '@/lib/format';
import type { BoardEntry } from '@/types';

/** Avatar, from an uploaded photo or the learner's initials. */
function Face({ entry, className = 'avatar' }: { entry: BoardEntry; className?: string }) {
  return (
    <span className={className} aria-hidden="true">
      {entry.avatar ? <img src={entry.avatar} alt="" /> : initials(entry.username || '?')}
    </span>
  );
}

/**
 * A top-three row, read as a race rather than a card.
 *
 * The three sit stacked at full width so the bars line up under one
 * another: the leader's runs the whole way and the others fall visibly
 * short of it, which is the gap stated as a length instead of
 * arithmetic. Side-by-side cards cannot do that — their bars never
 * share a baseline.
 *
 * The numeral is the one the path and the resources pages already use,
 * so the standing looks like the rest of DEMLX. Rank is told in red
 * alone: full strength for first, mixed back for second and third.
 */
function PodiumRow({ entry, place, leader, runnerUp }: {
  entry: BoardEntry; place: number; leader: number; runnerUp: number;
}) {
  const xp = entry.xp ?? 0;
  const { ref, value } = useCountUp(xp);
  const share = leader > 0 ? xp / leader : 0;

  return (
    <article
      className={`pod pod-medal pod-${place}${entry.you ? ' you' : ''}`}
      style={{ ['--share' as string]: String(share) }}
    >
      <span className="pod-n" aria-hidden="true">{pad2(place)}</span>

      <span className="pod-figure">
        <Face entry={entry} className="avatar pod-face" />
        {place === 1 ? (
          <span className="pod-crown" aria-hidden="true"><Icon name="leaderboard" /></span>
        ) : null}
      </span>

      <span className="pod-id">
        <b className="pod-name">{entry.you ? `${entry.username} (you)` : entry.username}</b>
        <span className="pod-meta">
          <span className="pod-tier">{entry.level || '—'}</span>
          {entry.demo ? <span className="demo-tag">sample</span> : null}
        </span>
      </span>

      <span className="pod-score" ref={ref}>
        {value.toLocaleString('en-US')} <i>xp</i>
      </span>

      <span className="pod-track">
        <i aria-hidden="true" />
        <em>
          {place === 1
            ? `${(xp - runnerUp).toLocaleString('en-US')} clear of second`
            : `${(leader - xp).toLocaleString('en-US')} behind the lead`}
        </em>
      </span>
    </article>
  );
}

function OpenSlot({ place }: { place: number }) {
  return (
    <article className={`pod pod-${place} pod-open`} style={{ ['--share' as string]: '0' }}>
      <span className="pod-n" aria-hidden="true">{pad2(place)}</span>
      <span className="pod-figure">
        <span className="avatar pod-face pod-ghost" aria-hidden="true" />
      </span>
      <span className="pod-id">
        <b className="pod-name">Open</b>
        <span className="pod-meta"><span className="pod-tier">waiting for a learner</span></span>
      </span>
      <span className="pod-score" />
      <span className="pod-track"><i aria-hidden="true" /><em>this place is unclaimed</em></span>
    </article>
  );
}

/**
 * Standings. The rows are server data: loadBoard() is the only thing
 * that changes when the API lands. Until then the learner's own row is
 * the single real one and the rest are seeded, which the page states
 * rather than leaving anyone to assume otherwise.
 */
export default function Leaderboard() {
  usePageTitle('Leaderboard');
  const profile = useProgress();
  const [rows, setRows] = useState<BoardEntry[]>([]);
  /* loadBoard() reads this to decide whether to include the learner's own
     row, so the board has to be rebuilt when the switch moves - otherwise
     turning it off in Settings left the row on screen until a remount,
     which is the one thing a privacy switch must not do */
  const { showOnBoard } = usePreferences();

  useEffect(() => {
    let alive = true;
    loadBoard(profile, tierOf(profile)).then(board => {
      if (alive) setRows([...board].sort((a, b) => (b.xp ?? 0) - (a.xp ?? 0)));
    });
    return () => { alive = false; };
  }, [profile, showOnBoard]);

  const rest = rows.slice(3);
  const mine = rows.findIndex(r => r.you);
  const leader = rows[0]?.xp ?? 0;
  const runnerUp = rows[1]?.xp ?? 0;

  return (
    <div className="wrap">
      <header className="page-head">
        <h1>Top Learners</h1>
        <p className="lead mt-m">
          Experience comes from finishing lessons, solving exercises and passing quizzes. Your own row is
          highlighted.
        </p>
      </header>

      {BOARD_IS_SAMPLE ? (
        <p className="board-note">
          <Icon name="info" />
          <span>
            <b>Sample standings.</b> Rows marked <i>sample</i> are placeholders so the ranking can be
            seen before the board goes live.
            {mine >= 0 ? ` Only your row is real — you are ${pad2(mine + 1)} against them.` : ''}
          </span>
        </p>
      ) : null}

      <section className="podium" aria-label="Top three learners">
        {[0, 1, 2].map(i => (
          rows[i]
            ? (
              <PodiumRow
                key={rows[i].id}
                entry={rows[i]}
                place={i + 1}
                leader={leader}
                runnerUp={runnerUp}
              />
            )
            : <OpenSlot key={`open-${i}`} place={i + 1} />
        ))}
      </section>

      <div className="section-tight" style={{ paddingTop: 26 }}>
        {rest.length ? (
          <table className="lb">
            <caption className="sr">Learners ranked by experience</caption>
            <thead>
              <tr>
                <th scope="col">#</th>
                <th scope="col">Learner</th>
                <th scope="col" className="lb-th-share">Standing</th>
                <th scope="col" className="lb-th-pts">XP</th>
                <th scope="col" className="lb-th-joined">Joined</th>
              </tr>
            </thead>
            <tbody>
              {rest.map((entry, i) => {
                const xp = entry.xp ?? 0;
                return (
                  <tr
                    key={entry.id}
                    className={entry.you ? 'you' : undefined}
                    style={{ ['--share' as string]: String(leader > 0 ? xp / leader : 0) }}
                  >
                    <td className="lb-rank">{pad2(i + 4)}</td>

                    <td>
                      <span className="lb-person">
                        <Face entry={entry} />
                        <span className="lb-id">
                          <b className="lb-name">
                            {entry.you ? `${entry.username} (you)` : entry.username}
                            {entry.demo ? <span className="demo-tag">sample</span> : null}
                          </b>
                          <span className="lb-tier">{entry.level || '—'}</span>
                        </span>
                      </span>
                    </td>

                    {/* the same bar the top three carry, so the whole board
                        is one race rather than a podium and a spreadsheet */}
                    <td className="lb-share">
                      <span className="lb-bar" aria-hidden="true"><i /></span>
                    </td>

                    <td className="lb-pts">{xp.toLocaleString('en-US')}</td>

                    <td className="lb-joined">{shortMonth(entry.joined)}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        ) : (
          <p className="lb-note">
            {rows.length
              ? 'The rest of the board fills in as more learners earn experience.'
              : 'No learners on the board yet.'}
          </p>
        )}
      </div>
    </div>
  );
}
