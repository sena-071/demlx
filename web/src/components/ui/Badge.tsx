import type { ReactNode } from 'react';

type BadgeTone = 'default' | 'red' | 'done';

export function Badge({ tone = 'default', children }: { tone?: BadgeTone; children: ReactNode }) {
  const tones: Record<BadgeTone, string> = { default: '', red: ' badge-red', done: ' badge-done' };
  return <span className={`badge${tones[tone]}`}>{children}</span>;
}

/** The three-bar difficulty meter. */
export function LevelMeter({ level, showLabel }: { level: string; showLabel?: boolean }) {
  return (
    <span className="level" data-level={level}>
      <i /><i /><i />
      {showLabel ? <span style={{ marginLeft: 6 }}>{level}</span> : null}
    </span>
  );
}

export function Chip({ children }: { children: ReactNode }) {
  return <span className="chip chip-plain">{children}</span>;
}
