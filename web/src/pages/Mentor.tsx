import { useEffect, useRef, useState } from 'react';
import { useLocation } from 'react-router-dom';
import { Button } from '@/components/ui/Button';
import { Icon } from '@/components/ui/Icon';
import { CAPABILITIES, CAPABILITY_BY_ID } from '@/data/mentor';
import type { Capability, CapabilityId } from '@/data/mentor';
import { usePageTitle } from '@/hooks/usePageTitle';
import { useMentor } from '@/hooks/useMentor';
import { mentor } from '@/services/mentor';
import type { MentorMessage } from '@/services/mentor';
import { fill, useMentorLimitsCopy } from '@/data/mentorLimits';
import { useLocale } from '@/hooks/useLocale';
import { limits as limitsStore, useMentorLimits } from '@/services/mentorLimits';

/** How long until asking opens again, in the reader's language. */
function relative(until: number, now: number, lang: string): string {
  const minutes = Math.max(1, Math.ceil((until - now) / 60000));
  const rtf = new Intl.RelativeTimeFormat(lang, { numeric: 'auto' });
  return minutes < 90 ? rtf.format(minutes, 'minute') : rtf.format(Math.round(minutes / 60), 'hour');
}

/**
 * Mentor's usage limits, as the API reported them (services/
 * mentorLimits.ts): the questions left, when the API counts them, and the
 * notices when a limit is reached or Mentor is off. The limits are the
 * same for every learner. Nothing here is counted in the browser; with no
 * report, it shows nothing.
 */
function useLimitsView() {
  const state = useMentorLimits();
  const lang = useLocale();
  const copy = useMentorLimitsCopy();
  const { search } = useLocation();
  const [now, setNow] = useState(() => Date.now());

  useEffect(() => { void limitsStore.load(search); }, [search]);
  /* measure "ask again in…" from when the report arrived, not from the first render */
  useEffect(() => { setNow(Date.now()); }, [state]);

  const l = state.status === 'known' ? state.limits : null;
  const sample = state.status !== 'unknown' && state.sample;
  const off = state.status === 'off';
  const pausedAt = l?.pausedUntil ? Date.parse(l.pausedUntil) : 0;
  const resetAt = l?.resetsAt ? Date.parse(l.resetsAt) : 0;
  const paused = pausedAt > now;
  /* the learner's own count is spent until it starts again (or until the
     API says otherwise, when it gives no time) */
  const used = l?.remaining === 0 && (!resetAt || resetAt > now);
  const opensAt = paused ? pausedAt : used ? resetAt : 0;

  /* while closed, keep the "ask again…" line current and reopen on time */
  useEffect(() => {
    if (!opensAt) return;
    const tick = window.setInterval(() => setNow(Date.now()), 30000);
    const open = window.setTimeout(() => setNow(Date.now()), Math.min(opensAt - Date.now() + 250, 2147483647));
    return () => { window.clearInterval(tick); window.clearTimeout(open); };
  }, [opensAt]);

  return {
    copy, sample, off, used, paused,
    locked: off || used || paused,
    left: l && l.remaining !== null && l.limit !== null && !used && (!resetAt || resetAt > now)
      ? fill(copy.left, { n: l.remaining, total: l.limit })
      : null,
    when: opensAt ? fill(copy.when, { when: relative(opensAt, now, lang) }) : copy.later,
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
  const limits = useLimitsView();
  const locked = limits.locked;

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
              <p className="ai-note">{limits.copy.note}</p>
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
          {limits.off ? (
            <div className="ai-limit" role="status">
              <p>{limits.copy.off}</p>
            </div>
          ) : limits.used || limits.paused ? (
            <div className="ai-limit" role="status">
              <p>{limits.used ? limits.copy.used : limits.copy.busy}</p>
              <p className="ai-limit-when">{limits.when}</p>
            </div>
          ) : null}
          {limits.left || limits.sample ? (
            <p className="ai-count" aria-live="polite">
              {limits.left}
              {limits.sample ? <span className="ai-tag is-note">{limits.copy.sample}</span> : null}
            </p>
          ) : null}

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
        </div>
      </section>
    </div>
  );
}
