import { Fragment, useId, useRef, useState } from 'react';
import type { KeyboardEvent, ReactNode } from 'react';
import { Icon } from '@/components/ui/Icon';
import { CODE_STAGE, MODEL_POINTS, MODEL_STAGE, PIPELINE_STAGE } from '@/data/landingSamples';
import type { Source } from '@/data/landingSamples';
import { useLanding } from '@/hooks/useLanding';
import { highlight } from '@/lib/highlight';
import { fill } from './fill';

const ORDER = ['code', 'pipeline', 'model'] as const;
type Stage = (typeof ORDER)[number];

/* ---------- the model plot ----------
   Marks are drawn in a stretched box with strokes that do not scale, so
   dots stay round at any width; the labels are HTML and stay readable. */
const MAX = 72;
const TICKS = [0, 20, 40, 60];
const at = (value: number) => (value / MAX) * 100;
const DOTS = MODEL_POINTS.map(([x, y]) => `M${at(x).toFixed(1)} ${(100 - at(y)).toFixed(1)}h0`).join('');

function ModelPlot() {
  const t = useLanding().stages.model;
  return (
    <figure className="lp-plot" dir="ltr">
      <span className="lp-plot-y" dir="auto">{t.predicted}</span>
      <div className="lp-plot-area" role="img" aria-label={t.alt}>
        <svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true" focusable="false">
          {TICKS.map(v => <path key={v} className="lp-plot-grid" d={`M0 ${100 - at(v)}H100`} />)}
          <path className="lp-plot-guess" d={`M0 ${100 - at(MODEL_STAGE.mean)}H100`} />
          <path className="lp-plot-ideal" d="M0 100L100 0" />
          <path className="lp-plot-dots" d={DOTS} />
        </svg>
        {TICKS.map(v => (
          <Fragment key={v}>
            <i className="lp-tick-y" style={{ bottom: `${at(v)}%` }}>{v}</i>
            <i className="lp-tick-x" style={{ left: `${at(v)}%` }}>{v}</i>
          </Fragment>
        ))}
        <b className="lp-plot-label is-ideal" dir="auto">{t.perfect}</b>
        <b className="lp-plot-label is-guess" dir="auto">{t.guess}</b>
      </div>
      <span className="lp-plot-x" dir="auto">{t.actual}</span>
    </figure>
  );
}

function CodeStage() {
  const t = useLanding().stages.code;
  return (
    <div className="lp-code" dir="ltr" translate="no">
      <pre tabIndex={0} role="group" aria-label={t.tab}><code dangerouslySetInnerHTML={{ __html: highlight(CODE_STAGE.code, 'python') }} /></pre>
      <p className="lp-out"><span dir="auto">{t.prints}</span><output>{CODE_STAGE.output}</output></p>
    </div>
  );
}

function PipelineStage() {
  const t = useLanding().stages.pipeline;
  return (
    <div className="lp-code" dir="ltr" translate="no">
      <table className="lp-rows">
        <caption>{PIPELINE_STAGE.file}</caption>
        <thead>
          <tr>
            {[t.order, t.customer, t.amount, t.result].map(head => <th key={head} scope="col"><bdi>{head}</bdi></th>)}
          </tr>
        </thead>
        <tbody>
          {PIPELINE_STAGE.rows.map((row, i) => (
            <tr key={i} className={row.problem ? 'is-out' : undefined} style={{ ['--i' as string]: i }}>
              <td>{row.id}</td>
              <td>{row.customer}</td>
              <td>{row.amount || <span className="lp-empty">&nbsp;</span>}</td>
              <td className="lp-verdict">
                <Icon name={row.problem ? 'close' : 'check'} />
                <bdi>{row.problem ?? t.kept}</bdi>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      <p className="lp-out"><output>{PIPELINE_STAGE.report}</output></p>
    </div>
  );
}

const SOURCES: Record<Stage, Source> = {
  code: CODE_STAGE.source, pipeline: PIPELINE_STAGE.source, model: MODEL_STAGE.source,
};

/**
 * The hero's evidence: one order file followed from code, through a
 * pipeline, to a model. Three real lesson excerpts behind the product's
 * own tabs. All three panels share one grid cell, so switching between
 * them never moves the page.
 */
export function StageWindow() {
  const t = useLanding().stages;
  const base = useId();
  const list = useRef<HTMLDivElement>(null);
  const [stage, setStage] = useState<Stage>('pipeline');

  const onKeyDown = (event: KeyboardEvent) => {
    const rtl = document.documentElement.dir === 'rtl';
    const now = ORDER.indexOf(stage);
    const next = {
      ArrowRight: now + (rtl ? -1 : 1), ArrowLeft: now + (rtl ? 1 : -1), Home: 0, End: ORDER.length - 1,
    }[event.key];
    if (next === undefined) return;
    event.preventDefault();
    const to = ORDER[(next + ORDER.length) % ORDER.length];
    setStage(to);
    list.current?.querySelector<HTMLButtonElement>(`[data-stage="${to}"]`)?.focus();
  };

  const body: Record<Stage, ReactNode> = { code: <CodeStage />, pipeline: <PipelineStage />, model: <ModelPlot /> };

  return (
    <div className="lp-window">
      <div className="tabs lp-stage-tabs" role="tablist" aria-label={t.label} ref={list} onKeyDown={onKeyDown}>
        {ORDER.map((id, i) => (
          <Fragment key={id}>
            {i ? <Icon name="chevronR" className="lp-stage-next" /> : null}
            <button
              type="button"
              role="tab"
              id={`${base}-t-${id}`}
              data-stage={id}
              aria-controls={`${base}-p-${id}`}
              aria-selected={stage === id}
              tabIndex={stage === id ? 0 : -1}
              onClick={() => setStage(id)}
            >
              {t[id].tab}
            </button>
          </Fragment>
        ))}
      </div>

      <div className="lp-panels">
        {ORDER.map(id => (
          <section
            key={id}
            className={`lp-panel${stage === id ? ' is-on' : ''}`}
            id={`${base}-p-${id}`}
            role="tabpanel"
            aria-labelledby={`${base}-t-${id}`}
            inert={stage !== id}
          >
            <p className="lp-say">{t[id].say}</p>
            {body[id]}
            <p className="lp-from">{fill(t.from, SOURCES[id])}</p>
          </section>
        ))}
      </div>
    </div>
  );
}
