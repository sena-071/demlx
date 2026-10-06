import { useEffect, useState } from 'react';
import { Badge } from '@/components/ui/Badge';
import { usePageTitle } from '@/hooks/usePageTitle';
import { useProgress } from '@/hooks/useProgress';
import { loadBoard } from '@/services/leaderboard';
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

function PodiumCard({ entry, place }: { entry: BoardEntry; place: number }) {
  return (
    <article className={`pod pod-${place}${entry.you ? ' you' : ''}`}>
      <span className="place">{pad2(place)}</span>
      <Face entry={entry} className="avatar pod-face" />
      <b className="pod-name">{entry.you ? `${entry.username} (you)` : entry.username}</b>
      <span className="badge pod-level">{entry.level || '—'}</span>
      <span className="pod-xp">{entry.xp ?? 0}</span>
      <span className="spec">xp</span>
      <span className="pod-joined">joined {shortMonth(entry.joined)}</span>
    </article>
  );
}

function OpenSlot({ place }: { place: number }) {
  return (
    <article className={`pod pod-${place} pod-open`}>
      <span className="place">{pad2(place)}</span>
      <span className="avatar pod-face pod-ghost" aria-hidden="true" />
      <b className="pod-name">Open</b>
      <span className="spec">waiting for a learner</span>
    </article>
  );
}

/**
 * Standings. The rows are server data: loadBoard() is the only thing
 * that changes when the API lands. Until then the sole genuine record
 * is the signed-in learner, so that is all this shows.
 */
export default function Leaderboard() {
  usePageTitle('Leaderboard');
  const profile = useProgress();
  const [rows, setRows] = useState<BoardEntry[]>([]);

  useEffect(() => {
    let alive = true;
    loadBoard(profile, tierOf(profile)).then(board => {
      if (alive) setRows([...board].sort((a, b) => (b.xp ?? 0) - (a.xp ?? 0)));
    });
    return () => { alive = false; };
  }, [profile]);

  const rest = rows.slice(3);

  return (
    <div className="wrap">
      <header className="page-head">
        <h1>Top Learners</h1>
        <p className="lead mt-m">
          Experience comes from finishing lessons, solving exercises and passing quizzes. Your own row is
          highlighted.
        </p>
      </header>

      <section className="podium" aria-label="Top three learners">
        {[0, 1, 2].map(i => (
          rows[i]
            ? <PodiumCard key={rows[i].id} entry={rows[i]} place={i + 1} />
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
                <th scope="col">Level</th>
                <th scope="col">XP</th>
                <th scope="col">Joined</th>
              </tr>
            </thead>
            <tbody>
              {rest.map((entry, i) => (
                <tr key={entry.id} className={entry.you ? 'you' : undefined}>
                  <td className="rank">{pad2(i + 4)}</td>
                  <td>
                    <span className="person">
                      <Face entry={entry} />
                      <b style={{ font: '600 14.5px/1.3 var(--sans)', color: 'var(--ink)' }}>
                        {entry.you ? `${entry.username} (you)` : entry.username}
                      </b>
                    </span>
                  </td>
                  <td><Badge>{entry.level || '—'}</Badge></td>
                  <td className="num">{entry.xp ?? 0}</td>
                  <td className="spec">{shortMonth(entry.joined)}</td>
                </tr>
              ))}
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
