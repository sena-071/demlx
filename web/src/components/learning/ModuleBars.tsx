import { moduleProgress } from '@/services/progress';
import type { Curriculum, Profile } from '@/types';

/**
 * A course drawn from its own curriculum: one bar per module, as tall as
 * the module is long, filled as far as the learner has gone through it.
 * It is decorative; the same numbers are written next to it as text.
 */
export function ModuleBars({ curriculum = [], profile, className = '' }: {
  curriculum?: Curriculum;
  profile: Profile;
  className?: string;
}) {
  const modules = curriculum.map(m => ({ id: m.id, ...moduleProgress(profile, m) }));
  const max = Math.max(1, ...modules.map(m => m.total));

  return (
    <span className={`mbars ${className}`} aria-hidden="true">
      {modules.map(m => (
        <span key={m.id} className="mbar" style={{ ['--h' as string]: String(m.total / max) }}>
          <i style={{ ['--f' as string]: String(m.total ? m.done / m.total : 0) }} />
        </span>
      ))}
    </span>
  );
}
