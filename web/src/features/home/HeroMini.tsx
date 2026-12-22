import { useEffect, useRef, useState } from 'react';
import { HERO_LESSON } from '@/data/heroLesson';
import { useCopy } from '@/hooks/useLocale';

/* ============================================================
   DEMLX — the hero on a phone (styles/hero-mini.css)
   Not the desktop rig made smaller: a composition drawn for a narrow
   screen, read top to bottom like the page itself.

     top     three data sources (a table, a CSV file, an API) whose lines
             run down into
     centre  a real DEMLX exercise: the first one in "What Is a Data
             Pipeline?", its solution typed line by line, then the result
             the checker printed (data/heroLesson.ts, verbatim)
     bottom  the result feeding a small network, whose output lights red

   It is SVG and HTML only, about the height of the phone's own screen
   left under the button. Motion plays once on entry and then only the
   data keeps flowing; it pauses off screen, and under reduced motion the
   last frame is shown from the start.
   ============================================================ */

const EX = HERO_LESSON.exercise;

/* just enough colouring to read as code: keywords, built-ins, strings */
const TOKEN = /(f?'[^']*')|\b(import|with|as|for|in|if|or)\b|\b(open|list|print|len)\b/g;
function colour(line: string) {
  const out: React.ReactNode[] = [];
  let last = 0;
  for (const m of line.matchAll(TOKEN)) {
    const at = m.index ?? 0;
    if (at > last) out.push(line.slice(last, at));
    const cls = m[1] ? 's' : m[2] ? 'k' : 'f';
    out.push(<span className={cls} key={at}>{m[0]}</span>);
    last = at + m[0].length;
  }
  out.push(line.slice(last));
  return out;
}

export function HeroMini() {
  const t = useCopy();
  const root = useRef<HTMLDivElement>(null);
  const [entered, setEntered] = useState(false);

  useEffect(() => {
    const el = root.current;
    if (!el) return;
    const frame = requestAnimationFrame(() => setEntered(true));
    // nothing animates while the hero is scrolled away
    const io = new IntersectionObserver(([e]) => el.classList.toggle('is-off', !e.isIntersecting));
    io.observe(el);
    return () => { cancelAnimationFrame(frame); io.disconnect(); };
  }, []);

  return (
    <div className={`hm${entered ? ' is-in' : ''}`} ref={root}>
      <p className="sr">{t.stage.mini}</p>
      <div className="hm-art" aria-hidden="true" dir="ltr">
        <svg className="hm-in" viewBox="0 0 320 70" focusable="false">
          {/* a table, a file, an API: the same three sources as on desktop */}
          <g className="hm-src" transform="translate(64 20) scale(.6)">
            <ellipse cx="0" cy="-18" rx="24" ry="7" />
            <path d="M-24 -18v34a24 7 0 0 0 48 0v-34M-24 -1a24 7 0 0 0 48 0" />
          </g>
          <g className="hm-src" transform="translate(160 20) scale(.6)">
            <path d="M-17 -24h22l12 12v36h-34z M5 -24v12h12 M-10 -2h20 M-10 6h20 M-10 14h13" />
          </g>
          <g className="hm-src" transform="translate(256 20) scale(.6)">
            <rect x="-26" y="-18" width="52" height="36" rx="9" />
            <path d="M-6 -8q-6 0 -6 4v3q0 3 -4 3q4 0 4 3v3q0 4 6 4M6 -8q6 0 6 4v3q0 3 4 3q-4 0 -4 3v3q0 4 -6 4" />
          </g>
          <path className="hm-pipe" d="M64 36C64 58 148 50 152 70" />
          <path className="hm-pipe" d="M160 38V70" />
          <path className="hm-pipe" d="M256 36C256 58 172 50 168 70" />
          <path className="hm-flow" d="M64 36C64 58 148 50 152 70" />
          <path className="hm-flow" style={{ animationDelay: '-.5s' }} d="M160 38V70" />
          <path className="hm-flow" style={{ animationDelay: '-1s' }} d="M256 36C256 58 172 50 168 70" />
        </svg>

        <div className="hm-card">
          <p className="hm-meta">
            <span className="hm-led" />
            <span>{HERO_LESSON.course}</span>
            <span className="hm-of">{HERO_LESSON.position.lesson}/{HERO_LESSON.position.of}</span>
          </p>
          <p className="hm-title">{EX.title}</p>
          <ol className="hm-code">
            {EX.solution.map((line, i) => (
              <li key={i} style={{ ['--i' as string]: i }}>{colour(line)}</li>
            ))}
          </ol>
          <p className="hm-result">
            <span className="hm-out-text">{EX.expected}</span>
            <span className="hm-pass">
              <svg viewBox="0 0 16 16" focusable="false"><path d="M3.5 8.5l3 3 6-7" /></svg>
              {EX.resultTitle}
            </span>
          </p>
        </div>

        <svg className="hm-net" viewBox="0 0 320 100" focusable="false">
          {/* the result feeds a small network: four units, then the output */}
          {[88, 136, 184, 232].map((x, i) => (
            <g key={x}>
              <path className="hm-pipe" d={`M160 0L${x} 44`} />
              <path className="hm-syn" style={{ ['--i' as string]: i }} d={`M160 0L${x} 44`} />
              <path className="hm-pipe" d={`M${x} 44L160 86`} />
              <path className="hm-syn is-late" style={{ ['--i' as string]: i }} d={`M${x} 44L160 86`} />
            </g>
          ))}
          {[88, 136, 184, 232].map((x, i) => (
            <circle className="hm-unit" style={{ ['--i' as string]: i }} cx={x} cy="44" r="6.5" key={x} />
          ))}
          <circle className="hm-y-ring" cx="160" cy="86" r="11" />
          <circle className="hm-y" cx="160" cy="86" r="7" />
        </svg>
      </div>
    </div>
  );
}
