import { useEffect, useRef, useState } from 'react';
import { useLocation } from 'react-router-dom';
import { Button, LinkButton } from '@/components/ui/Button';
import { Icon } from '@/components/ui/Icon';
import { CAPABILITIES, CAPABILITY_BY_ID } from '@/data/mentor';
import type { Capability, CapabilityId } from '@/data/mentor';
import { usePageTitle } from '@/hooks/usePageTitle';
import { useMentor } from '@/hooks/useMentor';
import { mentor } from '@/services/mentor';
import type { MentorMessage } from '@/services/mentor';
import { fill, usePlansCopy } from '@/data/plans';
import { useLocale } from '@/hooks/useLocale';
import { allowance as allowanceStore, useAllowance } from '@/services/plan';
import type { MentorAllowance } from '@/services/plan';

/** How long until asking opens again, in the reader's language. */
function relative(until: number, now: number, lang: string): string {
  const minutes = Math.max(1, Math.ceil((until - now) / 60000));
  const rtf = new Intl.RelativeTimeFormat(lang, { numeric: 'auto' });
  return minutes < 90 ? rtf.format(minutes, 'minute') : rtf.format(Math.round(minutes / 60), 'hour');
}

/**
 * What the plan allows, as the API reported it (services/plan.ts): the
 * count of questions left on Free, the fair-use line on Pro, and the
 * notices when the questions are used up or the shared capacity is
 * resting. Nothing here is counted in the browser; with no report, it
 * shows nothing.
 */
function useAllowanceView() {
  const state = useAllowance();
  const lang = useLocale();
  const copy = usePlansCopy().mentor;
  const { search } = useLocation();
  const [now, setNow] = useState(() => Date.now());

  useEffect(() => { void allowanceStore.load(search); }, [search]);
  /* measure "ask again in…" from when the report arrived, not from the first render */
  useEffect(() => { setNow(Date.now()); }, [state]);

  const a: MentorAllowance | null = state.status === 'known' ? state.allowance : null;
  const sample = state.status === 'known' && state.sample;
  const pausedAt = a?.pausedUntil ? Date.parse(a.pausedUntil) : 0;
  const paused = pausedAt > now;

  /* while paused, keep the "ask again in…" line current and reopen on time */
  useEffect(() => {
    if (!paused) return;
    const tick = window.setInterval(() => setNow(Date.now()), 30000);
    const open = window.setTimeout(() => setNow(Date.now()), Math.min(pausedAt - Date.now() + 250, 2147483647));
    return () => { window.clearInterval(tick); window.clearTimeout(open); };
  }, [paused, pausedAt]);

  const free = a?.plan === 'free' && a.included !== null && a.remaining !== null;
  const used = free && a.remaining === 0;
  return {
    a, sample, copy, used, paused,
    fresh: free && a.remaining === a.included,
    left: free ? fill(copy.left, { n: a.remaining ?? 0, total: a.included ?? 0 }) : a ? copy.fairUse : null,
    when: paused ? fill(copy.busyWhen, { when: relative(pausedAt, now, lang) }) : null,
    until: a?.plan === 'referral' && a.proUntil
      ? fill(copy.until, { date: new Intl.DateTimeFormat(lang, { day: 'numeric', month: 'long' }).format(new Date(a.proUntil)) })
      : null,
  };
}

/** One turn in the thread. */
function Message({ message }: { message: MentorMessage }) {
  const you = message.role === 'you';
  const cap = message.intent ? CAPABILITY_BY_ID[message.intent] : undefined;

  return (
    <article className={`ai-msg ai-${message.role}${message.placeholder ? ' is-placeholder' : ''}`}>
      <div className="ai-bubble">
        <span className="ai-who">
          {you ? 'You' : 'Mentor'}
          {cap && !you ? <span className="ai-tag">{cap.label}</span> : null}
          {message.placeholder ? <span className="ai-tag is-note">preview</span> : null}
        </span>

        {message.pending ? (
          <span className="ai-typing" role="status" aria-label="Working">
            <i /><i /><i />
          </span>
        ) : (
          <p className="ai-text">{message.text}</p>
        )}
      </div>
    </article>
  );
}

/**
 * Mentor. The thread, the composer and every state around them are
 * finished; the answer is the only thing stubbed, and the reply says so
 * rather than inventing one. See services/mentor.ts.
 */
export default function Mentor() {
  usePageTitle('Mentor');
  const thread = useMentor();
  const plan = useAllowanceView();
  const locked = plan.used || plan.paused;

  const [draft, setDraft] = useState('');
  const [intent, setIntent] = useState<CapabilityId | undefined>();
  const box = useRef<HTMLTextAreaElement>(null);
  const foot = useRef<HTMLDivElement>(null);

  /* a new turn should be the thing you are looking at */
  useEffect(() => {
    foot.current?.scrollIntoView({ block: 'end', behavior: 'smooth' });
  }, [thread.messages.length]);

  const send = () => {
    if (!draft.trim() || locked) return;
    mentor.send(draft, intent);
    setDraft('');
    setIntent(undefined);
  };

  const use = (c: Capability) => {
    setIntent(c.id);
    setDraft(c.prompt);
    box.current?.focus();
    /* caret after the prompt, so a half-written line can just be finished */
    window.requestAnimationFrame(() => {
      const el = box.current;
      if (el) el.selectionStart = el.selectionEnd = el.value.length;
    });
  };

  const empty = thread.messages.length === 0;

  return (
    <div className="wrap">
      <header className="page-head ai-head">
        <div>
          <p className="spec">your study partner</p>
          <h1 className="mt-s">Mentor</h1>
          <p className="lead mt-m">
            Ask anything about the course you are on. It already knows where you are.
          </p>
        </div>
        {empty ? null : (
          <Button variant="quiet" size="sm" onClick={() => mentor.clear()}>
            <Icon name="erase" /> Clear thread
          </Button>
        )}
      </header>

      <section className="ai-main" aria-label="Conversation">
        <div className="ai-thread">
          {empty ? (
            <div className="ai-welcome">
              <span className="ai-welcome-glyph" aria-hidden="true"><Icon name="mentor" /></span>
              <h2>What are you stuck on?</h2>
              {plan.fresh && plan.a ? (
                <p className="ai-plan-welcome">{fill(plan.copy.welcome, { total: plan.a.included ?? 0 })}</p>
              ) : null}
              <div className="ai-sugs">
                {CAPABILITIES.map(c => (
                  <button
                    key={c.id}
                    type="button"
                    className="ai-sug"
                    title={c.blurb}
                    onClick={() => use(c)}
                  >
                    <Icon name={c.icon} />
                    {c.label}
                  </button>
                ))}
              </div>
            </div>
          ) : (
            thread.messages.map(m => <Message key={m.id} message={m} />)
          )}
          <div ref={foot} />
        </div>

        <div className="ai-composer">
          {plan.used && plan.a ? (
            <div className="ai-limit" role="status">
              <p>{fill(plan.copy.used, { total: plan.a.included ?? 0 })}</p>
              <LinkButton to="/#pricing" size="sm">{plan.copy.seePlans}</LinkButton>
            </div>
          ) : null}
          {plan.paused ? (
            <div className="ai-limit" role="status">
              <p>{plan.copy.busy}</p>
              <p className="ai-limit-when">{plan.when ?? plan.copy.busyLater}</p>
              {plan.until ? <p className="ai-limit-when">{plan.until}</p> : null}
            </div>
          ) : null}
          {plan.left && !plan.used ? (
            <p className="ai-allowance" aria-live="polite">
              {plan.left}
              {plan.sample ? <span className="ai-tag is-note">{plan.copy.sample}</span> : null}
            </p>
          ) : null}
          {plan.used && plan.sample ? <p className="ai-allowance"><span className="ai-tag is-note">{plan.copy.sample}</span></p> : null}

          {plan.used ? null : <>
          {intent ? (
            <span className="ai-intent">
              <Icon name={CAPABILITY_BY_ID[intent].icon} />
              {CAPABILITY_BY_ID[intent].label}
              <button type="button" aria-label="Drop this" onClick={() => setIntent(undefined)}>
                <Icon name="close" />
              </button>
            </span>
          ) : null}

          <div className="ai-input">
            <label className="sr" htmlFor="ai-box">Ask Mentor</label>
            <textarea
              id="ai-box"
              ref={box}
              rows={1}
              className="ai-box"
              placeholder="Ask about this course, an error, or a concept that will not stick…"
              value={draft}
              onChange={e => setDraft(e.target.value)}
              onKeyDown={e => {
                if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); send(); }
              }}
              disabled={locked}
            />
            <Button size="sm" onClick={send} disabled={!draft.trim() || locked}>
              <Icon name="sendMessage" /><span className="sr">Send</span>
            </Button>
          </div>
          </>}
        </div>
      </section>
    </div>
  );
}
