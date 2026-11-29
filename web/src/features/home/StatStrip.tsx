import { useContent } from '@/hooks/useContent';
import { useCopy } from '@/hooks/useLocale';
import { useCountUp } from '@/hooks/useCountUp';
import { libraryCounts } from '@/services/content';

function Stat({ value, label }: { value: number; label: string }) {
  const { ref, value: shown } = useCountUp(value);
  return (
    <div className="stat">
      <div className="v" ref={ref}>{shown}</div>
      <div className="k">{label}</div>
    </div>
  );
}

/** Live counts from the course library, so the numbers are never stale. */
export function StatStrip() {
  const t = useCopy();
  const { library } = useContent();
  const counts = library
    ? libraryCounts(library)
    : { courses: 0, lessons: 0, exercises: 0, questions: 0 };

  return (
    <div className="stat-strip" id="stats">
      <Stat value={counts.courses} label={t.stats[0]} />
      <Stat value={counts.lessons} label={t.stats[1]} />
      <Stat value={counts.exercises} label={t.stats[2]} />
      <Stat value={counts.questions} label={t.stats[3]} />
    </div>
  );
}
