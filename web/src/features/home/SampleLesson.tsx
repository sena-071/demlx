import { useId, useState } from 'react';
import { Button, LinkButton } from '@/components/ui/Button';
import { Icon } from '@/components/ui/Icon';
import { SAMPLE } from '@/data/landingSamples';
import { useLanding } from '@/hooks/useLanding';
import { highlight } from '@/lib/highlight';

type Part = 'quantity' | 'price' | 'multiply' | 'print';
interface Verdict { parts: Record<Part, boolean>; intPrice: boolean }

/**
 * The check an exercise makes in the product, kept as honest as it is
 * there: it looks for the steps in the text of the answer, ignoring
 * spacing and comments, and never runs anything.
 */
function inspect(code: string): Verdict {
  const text = code.replace(/#[^\n]*/g, '').replace(/\s+/g, '');
  return {
    parts: {
      quantity: /\b(int|float)\(quantity\)/.test(text),
      price: /float\(price\)/.test(text),
      multiply: /\*/.test(text),
      print: /print\(/.test(text),
    },
    intPrice: /int\(price\)/.test(text),
  };
}

function WriteStep() {
  const t = useLanding().sample;
  const id = useId();
  const [code, setCode] = useState<string>(SAMPLE.write.starter);
  const [hint, setHint] = useState(false);
  const [verdict, setVerdict] = useState<Verdict | null>(null);

  const passed = verdict !== null && Object.values(verdict.parts).every(Boolean);

  return (
    <>
      <p className="lp-task" lang="en" dir="ltr">{SAMPLE.write.task}</p>
      <label className="lp-editor-label" htmlFor={`${id}-code`}>{t.editor}</label>
      <textarea
        className="textarea lp-editor"
        id={`${id}-code`}
        dir="ltr"
        lang="en"
        translate="no"
        rows={6}
        spellCheck={false}
        autoCapitalize="off"
        autoComplete="off"
        autoCorrect="off"
        aria-describedby={`${id}-honest`}
        value={code}
        onChange={event => { setCode(event.target.value); setVerdict(null); }}
      />
      <p className="lp-out" dir="ltr"><span dir="auto">{t.expected}</span><output>{SAMPLE.write.expected}</output></p>

      <div className="lp-actions">
        <Button onClick={() => setVerdict(inspect(code))}>{t.run}</Button>
        <Button variant="ghost" aria-expanded={hint} aria-controls={`${id}-hint`} onClick={() => setHint(v => !v)}>
          {hint ? t.hideHint : t.hint}
        </Button>
        <Button variant="link" onClick={() => { setCode(SAMPLE.write.starter); setVerdict(null); setHint(false); }}>
          {t.reset}
        </Button>
      </div>

      <p className="lp-hint" id={`${id}-hint`} hidden={!hint}>{t.hintText}</p>

      <div aria-live="polite">
        {verdict ? (
          <div className={`lp-verdict-box${passed ? ' is-right' : ''}`}>
            <p>{passed ? t.found : t.missing}</p>
            {passed ? null : (
              <ul>
                {(Object.keys(verdict.parts) as Part[]).map(part => (
                  <li key={part} className={verdict.parts[part] ? 'is-there' : undefined}>
                    <Icon name={verdict.parts[part] ? 'check' : 'close'} />
                    <span className="sr">{verdict.parts[part] ? '✓' : '✗'}</span>
                    {t.parts[part]}
                  </li>
                ))}
              </ul>
            )}
            {!verdict.parts.price && verdict.intPrice ? <p>{t.intPrice}</p> : null}
          </div>
        ) : null}
      </div>
      <p className="lp-from" id={`${id}-honest`}>{t.honest}</p>
    </>
  );
}

function CheckStep() {
  const t = useLanding().sample;
  const name = useId();
  const [pick, setPick] = useState<number | null>(null);
  const { question, options, answer, why } = SAMPLE.check;

  return (
    <>
      <fieldset className="lp-quiz" lang="en" dir="ltr">
        <legend>{question}</legend>
        {options.map((option, i) => {
          const state = pick === null ? '' : i === answer ? ' is-right' : i === pick ? ' is-wrong' : '';
          return (
            <label key={option} className={`lp-option${state}`}>
              <input type="radio" name={name} checked={pick === i} onChange={() => setPick(i)} />
              <span>{option}</span>
              {state ? <Icon name={i === answer ? 'check' : 'close'} /> : null}
            </label>
          );
        })}
      </fieldset>
      <div aria-live="polite">
        {pick !== null ? (
          <div className={`lp-verdict-box${pick === answer ? ' is-right' : ''}`}>
            <p>{pick === answer ? t.right : t.wrong}</p>
            <p lang="en" dir="ltr">{why}</p>
          </div>
        ) : null}
      </div>
      <p className="lp-from">{t.quizNote}</p>
    </>
  );
}

/**
 * How a lesson works, shown by letting a visitor do part of one. State
 * lives in this component only: no account, no points, nothing stored.
 */
export function SampleLesson() {
  const t = useLanding().sample;
  return (
    <section className="lp-section lp-band" id="try">
      <div className="lp-wrap">
        <header className="lp-head">
          <h2>{t.head}</h2>
          <p>{t.lead}</p>
        </header>

        <ol className="lp-method">
          <li>
            <div className="lp-step"><h3>{t.read.t}</h3><p>{t.read.p}</p></div>
            <div className="lp-step-body lp-reading" lang="en" dir="ltr">
              {SAMPLE.read.map(text => <p key={text}>{text}</p>)}
            </div>
          </li>
          <li>
            <div className="lp-step"><h3>{t.see.t}</h3><p>{t.see.p}</p></div>
            <div className="lp-step-body">
              <div className="lp-code" dir="ltr" translate="no">
                <pre tabIndex={0} role="group" aria-label={t.see.t}><code dangerouslySetInnerHTML={{ __html: highlight(SAMPLE.see.code, 'python') }} /></pre>
                <p className="lp-out"><span dir="auto">{t.prints}</span><output>{SAMPLE.see.output}</output></p>
              </div>
            </div>
          </li>
          <li>
            <div className="lp-step"><h3>{t.write.t}</h3><p>{t.write.p}</p></div>
            <div className="lp-step-body"><WriteStep /></div>
          </li>
          <li>
            <div className="lp-step"><h3>{t.check.t}</h3><p>{t.check.p}</p></div>
            <div className="lp-step-body"><CheckStep /></div>
          </li>
        </ol>

        <div className="lp-next">
          <p>{t.done}</p>
          <LinkButton to="/register" size="lg">{t.start} <Icon name="arrow" className="arr" /></LinkButton>
        </div>
      </div>
    </section>
  );
}
