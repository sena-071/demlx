import { useEffect, useRef, useState } from 'react';
import { Button } from '@/components/ui/Button';
import { Icon } from '@/components/ui/Icon';
import { CAPABILITIES, CAPABILITY_BY_ID } from '@/data/mentor';
import type { Capability, CapabilityId } from '@/data/mentor';
import { usePageTitle } from '@/hooks/usePageTitle';
import { useMentor } from '@/hooks/useMentor';
import { mentor } from '@/services/mentor';
import type { MentorMessage } from '@/services/mentor';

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

  const [draft, setDraft] = useState('');
  const [intent, setIntent] = useState<CapabilityId | undefined>();
  const box = useRef<HTMLTextAreaElement>(null);
  const foot = useRef<HTMLDivElement>(null);

  /* a new turn should be the thing you are looking at */
  useEffect(() => {
    foot.current?.scrollIntoView({ block: 'end', behavior: 'smooth' });
  }, [thread.messages.length]);

  const send = () => {
    if (!draft.trim()) return;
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
            />
            <Button size="sm" onClick={send} disabled={!draft.trim()}>
              <Icon name="sendMessage" /><span className="sr">Send</span>
            </Button>
          </div>
        </div>
      </section>
    </div>
  );
}
