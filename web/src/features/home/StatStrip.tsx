import { counts } from 'virtual:demlx-counts';
import { useCopy } from '@/hooks/useLocale';
import { useCountUp } from '@/hooks/useCountUp';

/* the final number is in the page from the first paint: screen readers and
   anyone who never scrolls the strip into view read it as it is, and the
   count-up only runs on the visible copy, inside a box already sized to it */
function Stat({ value, label }: { value: number; label: string }) {
  const { ref, value: shown } = useCountUp<HTMLSpanElement>(value);
  return (
    <div className="stat">
      <div className="v">
        <span className="sr">{value}</span>
        <span className="v-run" aria-hidden="true">
          <span className="v-final">{value}</span>
          <span className="v-now" ref={ref}>{shown}</span>
        </span>
      </div>
      <div className="k">{label}</div>
    </div>
  );
}

/** The size of the course library, counted from the course files when the
    site is built, so the numbers are never stale and never start at zero. */
export function StatStrip() {
  const t = useCopy();
  return (
    <div className="stat-strip" id="stats">
      <Stat value={counts.courses} label={t.stats[0]} />
      <Stat value={counts.lessons} label={t.stats[1]} />
      <Stat value={counts.exercises} label={t.stats[2]} />
      <Stat value={counts.questions} label={t.stats[3]} />
    </div>
  );
}
