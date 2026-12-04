import { TRACKS } from '@/data/tracks';
import { courseProgress, trackProgress } from '@/services/progress';
import { pad2 } from '@/lib/format';
import type { ContentLibrary, Course, Profile } from '@/types';

/*
 * The path drawn as what it is named after: a loss curve going down.
 * Every course is a step on the curve, and the learner's own "loss"
 * (1 − share of the path done) is the red point sliding towards zero.
 * The chart is a picture only: the course list on the page is the way in.
 */

const W = 560;
const H = 290;
const M = { l: 46, r: 18, t: 34, b: 42 };
const IW = W - M.l - M.r;
const IH = H - M.t - M.b;

/** A gently decaying loss, so the steep start and the long flat end read at a glance. */
const lossAt = (x: number) => 0.05 + 0.95 * Math.exp(-3.1 * x);
const px = (x: number) => M.l + x * IW;
const py = (loss: number) => M.t + (1 - loss) * IH;

function curve(from: number, to: number) {
  const n = Math.max(2, Math.round((to - from) * 80));
  let d = '';
  for (let i = 0; i <= n; i++) {
    const x = from + ((to - from) * i) / n;
    d += `${i ? 'L' : 'M'}${px(x).toFixed(1)},${py(lossAt(x)).toFixed(1)}`;
  }
  return d;
}

export function DescentChart({ library, profile }: { library: ContentLibrary; profile: Profile }) {
  const steps: { course: Course; track: string; pct: number; state: 'done' | 'current' | 'todo' }[] = [];
  let done = 0;
  let total = 0;
  for (const track of TRACKS) {
    for (const course of trackProgress(profile, library, track.name).courses) {
      const p = courseProgress(profile, course.id, library.curricula[course.id]);
      steps.push({ course, track: track.name, pct: p.pct, state: p.complete ? 'done' : p.started ? 'current' : 'todo' });
      done += p.done;
      total += p.total;
    }
  }

  const progress = total ? done / total : 0;
  const n = steps.length;
  const xOf = (i: number) => (n > 1 ? i / (n - 1) : 0);
  const firstOpen = steps.findIndex(s => s.state !== 'done');
  const here = firstOpen === -1 ? Math.max(0, n - 1) : firstOpen;
  /* The courses sit evenly along the curve, so the learner is placed between
     the course they are on and the next one, as far as they are through it;
     on the last course there is no next one, so they wait on its point. */
  const youX = firstOpen === -1
    ? (n ? 1 : 0)
    : here < n - 1
      ? xOf(here) + (steps[here].pct / 100) * (xOf(here + 1) - xOf(here))
      : xOf(here);
  const boundary = steps.findIndex(s => s.track !== steps[0]?.track);
  const loss = 1 - progress;

  return (
    <figure className="descent">
      <figcaption className="descent-read">
        <span className="descent-loss">{loss.toFixed(3)}</span>
        <span className="descent-what">
          <b>Your loss</b>
          <span>
            {progress === 0
              ? `It drops with every lesson you finish and reaches 0 at the end of course ${n}.`
              : progress >= 1
                ? 'Zero. Every course on the path is done.'
                : `${Math.round(progress * 100)}% of the path done. Next stop: ${steps[here]?.course.title}.`}
          </span>
        </span>
      </figcaption>

      <svg
        viewBox={`0 0 ${W} ${H}`}
        className="descent-svg"
        role="img"
        aria-label={`Learning path as a loss curve: ${n} courses, ${Math.round(progress * 100)}% done, current course ${here + 1}, ${steps[here]?.course.title ?? ''}.`}
      >
        <defs>
          <linearGradient id="descent-fill" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor="var(--red)" stopOpacity="0.16" />
            <stop offset="1" stopColor="var(--red)" stopOpacity="0" />
          </linearGradient>
        </defs>

        {/* axes */}
        <line x1={M.l} y1={M.t} x2={M.l} y2={M.t + IH} className="descent-axis" />
        <line x1={M.l} y1={M.t + IH} x2={M.l + IW} y2={M.t + IH} className="descent-axis" />
        <text x={M.l - 10} y={py(1) + 4} textAnchor="end" className="descent-tick">1.0</text>
        <text x={M.l - 10} y={py(0) + 4} textAnchor="end" className="descent-tick">0</text>
        <text x={M.l - 10} y={M.t - 14} textAnchor="end" className="descent-tick">loss</text>

        {/* the two tracks */}
        {boundary > 0 ? (
          <>
            <line x1={px((xOf(boundary - 1) + xOf(boundary)) / 2)} x2={px((xOf(boundary - 1) + xOf(boundary)) / 2)} y1={M.t - 6} y2={M.t + IH} className="descent-split" />
            <text x={px(0) + 14} y={M.t - 14} className="descent-track">{steps[0].track}</text>
            <text x={px((xOf(boundary - 1) + xOf(boundary)) / 2) + 8} y={M.t - 14} className="descent-track">{steps[boundary].track}</text>
          </>
        ) : null}

        {/* curve: what is behind the learner in red, the rest still ahead */}
        <path d={`${curve(0, 1)}L${px(1)},${M.t + IH}L${px(0)},${M.t + IH}Z`} fill="url(#descent-fill)" />
        <path d={curve(0, 1)} className="descent-ahead" />
        {youX > 0 ? <path d={curve(0, youX)} className="descent-behind" /> : null}

        {/* one step per course */}
        {steps.map((s, i) => {
          const x = px(xOf(i));
          const y = py(lossAt(xOf(i)));
          return (
            <g key={s.course.id} className={`descent-step is-${s.state}`} aria-hidden="true">
              <title>{`${pad2(i + 1)} · ${s.course.title} · ${s.pct}%`}</title>
              <circle cx={x} cy={y} r="14" className="descent-hit" />
              <circle cx={x} cy={y} r={s.state === 'todo' ? 5 : 6.5} className="descent-node" />
              <text x={x} y={M.t + IH + 22} textAnchor="middle" className="descent-n">{pad2(i + 1)}</text>
            </g>
          );
        })}

        {/* the learner */}
        <g className="descent-you" transform={`translate(${px(youX)},${py(lossAt(youX))})`}>
          <circle r="16" className="descent-you-halo" />
          <circle r="7" className="descent-you-dot" />
        </g>
      </svg>
    </figure>
  );
}
