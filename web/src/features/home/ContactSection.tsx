import { useEffect, useLayoutEffect, useRef, useState } from 'react';
import { useTheme } from '@/app/ThemeProvider';
import { Button } from '@/components/ui/Button';
import { Icon } from '@/components/ui/Icon';
import { Reveal } from '@/components/ui/Reveal';
import { PHONE, useSiteCopy } from '@/data/siteCopy';
import { CONTACT_SOCIALS } from '@/data/socials';
import { useCopy, useLocale } from '@/hooks/useLocale';
import { isEmail } from '@/lib/format';
import { consent as consentStore, openCookieSettings, useConsent } from '@/services/consent';
import { CONTACT_LIMITS, CONTACT_SENDING, sendContact } from '@/services/contact';
import { contactDraft } from '@/services/contactDraft';
import type { ContactResult } from '@/services/contact';
import { isSetupError, loadTurnstile, TURNSTILE_SITE_KEY, turnstileLanguage } from '@/services/turnstile';

/* ============================================================
   DEMLX — contact: the ways to reach us beside a three-field form, both
   set straight on the page (styles/home-refine.css), no card behind them.

   The fields can always be filled in. Sending needs three things: valid
   fields, Cloudflare Turnstile's check (its own widget, just above the
   button), and a server to send to (services/contact.ts). Until all three
   are there the button is marked unavailable and a line beside it says
   what is missing; it is truly disabled only while a message is on its
   way. The form reports exactly what the server answered, keeps what was
   typed when anything fails, and stores nothing.
   ============================================================ */

/* the published address; a mailto link, which says nothing about whether
   the mailbox behind it is live yet */
const EMAIL = (import.meta.env.VITE_CONTACT_EMAIL ?? '').trim() || 'contact@demlx.dev';

type Field = 'name' | 'email' | 'message';
const FIELDS: Field[] = ['name', 'email', 'message'];
const VALID: Record<Field, (v: string) => boolean> = {
  name: v => { const n = v.trim().length; return n >= CONTACT_LIMITS.name[0] && n <= CONTACT_LIMITS.name[1]; },
  email: v => v.trim().length <= CONTACT_LIMITS.email[1] && isEmail(v.trim()),
  message: v => { const n = v.trim().length; return n >= CONTACT_LIMITS.message[0] && n <= CONTACT_LIMITS.message[1]; },
};
const EMPTY: Record<Field, string> = { name: '', email: '', message: '' };

export function ContactSection() {
  const t = useCopy();
  const c = useSiteCopy().contact;

  return (
    <section className="section contact-sec" id="contact">
      <div className="wrap">
        {/* the title block heads the section, centred, as every other section's does */}
        <Reveal className="section-head contact-head">
          <p className="spec">{t.contact.spec}</p>
          {/* focusable from script only: a plan's button moves focus here */}
          <h2 id="contact-head" tabIndex={-1}>{t.contact.head}</h2>
          <p className="lead">{t.contact.lead}</p>
        </Reveal>

        <div className="contact-grid mt-l">
        <Reveal className="contact-aside">
          <dl className="contact-list">
            <div>
              <dt>{c.emailLabel}</dt>
              <dd><a href={`mailto:${EMAIL}`} dir="ltr">{EMAIL}</a></dd>
            </div>
            <div>
              <dt>{c.phoneLabel}</dt>
              <dd><a href={`tel:${PHONE.tel}`} dir="ltr">{PHONE.display}</a></dd>
            </div>
            <div>
              <dt>{c.locationLabel}</dt>
              <dd>{c.location}</dd>
            </div>
            <div>
              <dt>{c.followLabel}</dt>
              <dd>
                <ul className="contact-socials">
                  {CONTACT_SOCIALS.map(s => (
                    <li key={s.name}>
                      {s.url ? (
                        <a
                          className="ibtn" href={s.url} target="_blank" rel="noopener noreferrer"
                          aria-label={c.socialOpens.replace('{name}', s.name)}
                        >
                          <Icon name={s.icon} />
                        </a>
                      ) : (
                        /* no confirmed address yet: the mark responds to the
                           pointer like the others, and says it is not a link */
                        <span className="ibtn is-pending" role="img" aria-label={`${s.name}: ${c.linkSoon}`} title={`${s.name}: ${c.linkSoon}`}>
                          <Icon name={s.icon} />
                        </span>
                      )}
                    </li>
                  ))}
                </ul>
              </dd>
            </div>
          </dl>
        </Reveal>

        <ContactForm />
        </div>
      </div>
    </section>
  );
}

type Phase = 'idle' | 'sending' | 'sent';
/* where Cloudflare's check stands: waiting for the form to come near,
   loading the script, drawn, passed, expired (it renews itself), failing
   and retrying, the script blocked, a key or address Cloudflare will not
   serve, or a browser it cannot run in */
type Check = 'waiting' | 'loading' | 'shown' | 'passed' | 'expired' | 'retrying' | 'failed' | 'setup' | 'unsupported';

function ContactForm() {
  const c = useSiteCopy().contact;
  const lang = useLocale();
  const { theme } = useTheme();
  const checkOn = useConsent().turnstile;

  const [values, setValues] = useState(EMPTY);
  /* a plan's button offers a first line for the message (services/
     contactDraft.ts): taken only while the message is empty, never sent */
  const seen = useRef(contactDraft.get()?.seq ?? 0);
  useEffect(() => contactDraft.subscribe(() => {
    const ask = contactDraft.get();
    if (!ask || ask.seq <= seen.current) return;
    seen.current = ask.seq;
    // an empty message carries no error (leave() clears it), so none to reset
    setValues(cur => (cur.message.trim() ? cur : { ...cur, message: ask.text }));
  }), []);
  const [errors, setErrors] = useState<Partial<Record<Field, boolean>>>({});
  const [alert, setAlert] = useState(false);
  const [phase, setPhase] = useState<Phase>('idle');
  const [result, setResult] = useState<Exclude<ContactResult, { ok: true }> | null>(null);
  const [until, setUntil] = useState(0);
  const [now, setNow] = useState(() => Date.now());
  const [check, setCheck] = useState<Check>('waiting');
  const [token, setToken] = useState('');
  const [flag, setFlag] = useState<'missing' | 'expired' | 'failed' | null>(null);
  const [near, setNear] = useState(false);
  const [attempt, setAttempt] = useState(0);
  const [compact, setCompact] = useState(false);

  const form = useRef<HTMLFormElement>(null);
  const slot = useRef<HTMLDivElement>(null);
  const widget = useRef<string | null>(null);
  const busy = useRef(false);
  // after a confirmed send the form is replaced: move focus to the
  // confirmation, and back to the first field when writing another
  const sentHead = useRef<HTMLHeadingElement>(null);
  const after = useRef<Phase | null>(null);
  useEffect(() => {
    if (phase === 'sent') sentHead.current?.focus();
    else if (after.current === 'sent') document.getElementById('c-name')?.focus();
    after.current = phase;
  }, [phase]);

  const fieldId = (f: Field) => `c-${f}`;
  const messages: Record<Field, string> = { name: c.errName, email: c.errEmail, message: c.errMessage };

  /* Cloudflare's script loads only once the form is about to be seen */
  useEffect(() => {
    if (near) return;
    const el = form.current;
    if (!el) return;
    const io = new IntersectionObserver(([e]) => { if (e.isIntersecting) setNear(true); }, { rootMargin: '600px 0px' });
    io.observe(el);
    return () => io.disconnect();
  }, [near]);

  const open = phase !== 'sent';

  /* the normal widget is 300px wide: a narrower column gets Cloudflare's
     compact one (150 x 140). Measured before paint, and again on resize,
     so its space is held from the start and nothing jumps. */
  useLayoutEffect(() => {
    if (!checkOn || !open) return;
    let frame = 0;
    const measure = () => {
      const w = slot.current?.clientWidth ?? 300;
      setCompact(w > 0 && w < 300);
    };
    measure();
    const onResize = () => { cancelAnimationFrame(frame); frame = requestAnimationFrame(measure); };
    window.addEventListener('resize', onResize);
    return () => { cancelAnimationFrame(frame); window.removeEventListener('resize', onResize); };
  }, [checkOn, open]);

  /* the widget: drawn while the form is open, in the site's theme and
     language, drawn again when either changes or after "Try again" */
  useEffect(() => {
    if (!checkOn || !near || !open) return;
    let live = true;
    setCheck('loading');
    setToken('');
    loadTurnstile().then(ts => {
      const host = slot.current;
      if (!live || !host) return;
      host.replaceChildren();
      const target = document.createElement('div');
      host.appendChild(target);
      const id = ts.render(target, {
        sitekey: TURNSTILE_SITE_KEY,
        action: 'contact',
        theme: theme === 'light' ? 'light' : 'dark',
        language: turnstileLanguage(lang),
        size: compact ? 'compact' : 'normal',
        appearance: 'always',
        'refresh-expired': 'auto',
        'response-field': false,
        callback: (value: string) => {
          if (!live) return;
          setToken(value);
          setCheck('passed');
          setFlag(f => (f === 'missing' ? null : f));
        },
        // an unused token lasts 300s; Turnstile then fetches a new one itself
        'expired-callback': () => { if (live) { setToken(''); setCheck('expired'); } },
        'timeout-callback': () => { if (live) { setToken(''); setCheck('expired'); } },
        'unsupported-callback': () => { if (live) { setToken(''); setCheck('unsupported'); } },
        'error-callback': (code: string) => {
          if (!live) return true;
          setToken('');
          if (isSetupError(String(code))) {
            setCheck('setup');
            return true; // handled: a retry cannot fix a key or a hostname
          }
          setCheck('retrying');
          return false; // Turnstile retries by itself
        },
      });
      widget.current = id ?? null;
      setCheck(cur => (cur === 'loading' ? 'shown' : cur));
    }).catch(() => { if (live) setCheck('failed'); });
    return () => {
      live = false;
      const id = widget.current;
      widget.current = null;
      if (id && window.turnstile) {
        try { window.turnstile.remove(id); } catch { /* already gone */ }
      }
      slot.current?.replaceChildren();
    };
  }, [checkOn, near, open, theme, lang, compact, attempt]);

  /* the cooldown after "too many messages" counts down to zero */
  useEffect(() => {
    if (until <= now) return;
    const id = window.setInterval(() => setNow(Date.now()), 1000);
    return () => window.clearInterval(id);
  }, [until, now]);
  const wait = Math.max(0, Math.ceil((until - now) / 1000));

  /* a token is good for one check: after any failed send, a fresh one */
  const resetCheck = () => {
    setToken('');
    const id = widget.current;
    if (id && window.turnstile) {
      try { window.turnstile.reset(id); setCheck('shown'); return; } catch { /* draw it again below */ }
    }
    setAttempt(a => a + 1);
  };

  const set = (f: Field, v: string) => {
    setValues(cur => ({ ...cur, [f]: v }));
    if (errors[f] && VALID[f](v)) setErrors(e => ({ ...e, [f]: false }));
  };
  const leave = (f: Field) => {
    if (!values[f].trim()) { setErrors(e => ({ ...e, [f]: false })); return; }
    setErrors(e => ({ ...e, [f]: !VALID[f](values[f]) }));
  };

  const sending = phase === 'sending';
  const valid = FIELDS.every(f => VALID[f](values[f]));
  const ready = CONTACT_SENDING && valid && token !== '' && wait === 0 && !sending;

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (busy.current || wait > 0) return;
    const next: Partial<Record<Field, boolean>> = {};
    FIELDS.forEach(f => { next[f] = !VALID[f](values[f]); });
    setErrors(next);
    const firstBad = FIELDS.find(f => next[f]);
    if (firstBad) {
      setAlert(true);
      document.getElementById(fieldId(firstBad))?.focus();
      return;
    }
    setAlert(false);
    if (!token) {
      setFlag('missing');
      slot.current?.closest<HTMLElement>('.ts')?.focus();
      return;
    }
    // nowhere to send to yet: the line beside the button already says so
    if (!CONTACT_SENDING) return;
    busy.current = true;
    setFlag(null);
    setPhase('sending');
    setResult(null);
    const r = await sendContact(values, token);
    busy.current = false;
    if (r.ok) {
      setValues(EMPTY);
      setToken('');
      setPhase('sent');
      return;
    }
    setPhase('idle');
    resetCheck();
    if (r.kind === 'check') setFlag('failed');
    else if (r.kind === 'check-expired') setFlag('expired');
    else setResult(r);
    if (r.kind === 'rate') { const t0 = Date.now(); setNow(t0); setUntil(t0 + r.retryAfter * 1000); }
  };

  if (phase === 'sent') {
    return (
      <div className="contact-form contact-sent" role="status">
        <span className="contact-sent-glyph" aria-hidden="true"><Icon name="check" /></span>
        <h3 ref={sentHead} tabIndex={-1}>{c.sentHead}</h3>
        <p>{c.sentBody}</p>
        <Button variant="quiet" onClick={() => { setPhase('idle'); setFlag(null); }}>{c.another}</Button>
      </div>
    );
  }

  const problem = result ? ({
    invalid: c.errInvalid, 'too-large': c.errTooLarge, offline: c.errOffline,
    unavailable: c.errUnavailable, server: c.errServer, rate: c.errRate.replace('{s}', String(wait)),
    check: c.checkFailed, 'check-expired': c.checkServerExpired,
  } as const)[result.kind] : '';
  const flagNote = flag === 'missing' ? c.checkMissing : flag === 'expired' ? c.checkServerExpired : flag === 'failed' ? c.checkFailed : '';
  const checkNote = ({
    waiting: '', shown: '', passed: '',
    loading: c.checkLoading, expired: c.checkExpired, retrying: c.checkRetrying,
    failed: c.checkLoadFailed, setup: c.checkSetup, unsupported: c.checkUnsupported,
  } as const)[check];
  const checkBad = check === 'retrying' || check === 'failed' || check === 'setup' || check === 'unsupported';
  const sendNote = !CONTACT_SENDING ? c.sendOff : !ready && !sending && wait === 0 ? c.sendNeeds : '';

  return (
    <form className="contact-form" ref={form} noValidate onSubmit={submit} aria-label={c.formLabel} aria-busy={sending || undefined}>
      <div className="alert" role="alert" hidden={!alert}>
        <Icon name="alert" />
        <div><b>{c.alertTitle}</b> <span>{c.alertBody}</span></div>
      </div>

      <div className="contact-fields">
        <div className="field">
          <label className="label" htmlFor={fieldId('name')}>{c.name}</label>
          <input
            className="input" id={fieldId('name')} name="name" type="text" autoComplete="name"
            required minLength={CONTACT_LIMITS.name[0]} maxLength={CONTACT_LIMITS.name[1]}
            value={values.name} aria-invalid={errors.name || undefined}
            aria-describedby={errors.name ? 'c-name-err' : undefined}
            onChange={e => set('name', e.target.value)} onBlur={() => leave('name')}
          />
          {errors.name ? <span className="err" id="c-name-err"><Icon name="alert" /><span>{messages.name}</span></span> : null}
        </div>
        <div className="field">
          <label className="label" htmlFor={fieldId('email')}>{c.email}</label>
          <input
            className="input" id={fieldId('email')} name="email" type="email" inputMode="email" autoComplete="email"
            spellCheck={false} autoCapitalize="off" dir="ltr"
            required maxLength={CONTACT_LIMITS.email[1]}
            value={values.email} aria-invalid={errors.email || undefined}
            aria-describedby={errors.email ? 'c-email-err' : undefined}
            onChange={e => set('email', e.target.value)} onBlur={() => leave('email')}
          />
          {errors.email ? <span className="err" id="c-email-err"><Icon name="alert" /><span>{messages.email}</span></span> : null}
        </div>
        <div className="field">
          <label className="label" htmlFor={fieldId('message')}>{c.message}</label>
          <textarea
            className="textarea" id={fieldId('message')} name="message" rows={5}
            required minLength={CONTACT_LIMITS.message[0]} maxLength={CONTACT_LIMITS.message[1]}
            value={values.message} aria-invalid={errors.message || undefined}
            aria-describedby={`c-message-count${errors.message ? ' c-message-err' : ''}`}
            onChange={e => set('message', e.target.value)} onBlur={() => leave('message')}
          />
          <span className="contact-count" id="c-message-count">
            <bdi dir="ltr">{values.message.length.toLocaleString(lang)} / {CONTACT_LIMITS.message[1].toLocaleString(lang)}</bdi>
          </span>
          {errors.message ? <span className="err" id="c-message-err"><Icon name="alert" /><span>{messages.message}</span></span> : null}
        </div>
      </div>

      {/* Cloudflare's own widget, never an imitation of it */}
      <div className="ts" tabIndex={-1} aria-label={c.checkLabel} role="group">
        {!checkOn ? (
          <div className="ts-off">
            <p>{c.checkOff}</p>
            <div className="ts-acts">
              <Button variant="ghost" size="sm" onClick={() => consentStore.set({ turnstile: true })}>{c.checkTurnOn}</Button>
              <button type="button" className="contact-textbtn" onClick={openCookieSettings}>{c.checkSettings}</button>
            </div>
          </div>
        ) : (
          <>
            <div className={`ts-slot${compact ? ' is-compact' : ''}`} ref={slot} />
            <p className={`ts-msg${checkBad ? ' is-bad' : ''}`} role="status" hidden={!checkNote}>
              {checkNote}
              {check === 'retrying' || check === 'failed' ? (
                <>
                  {' '}
                  <button type="button" className="contact-textbtn" onClick={() => setAttempt(a => a + 1)}>{c.checkRetry}</button>
                </>
              ) : null}
            </p>
          </>
        )}
        {flagNote ? <p className="err" role="alert"><Icon name="alert" /><span>{flagNote}</span></p> : null}
      </div>

      {problem ? (
        <p className="contact-problem" role="alert">
          <Icon name="alert" />
          <span>
            {problem}
            {result && 'requestId' in result && result.requestId ? <> {c.reference}: <bdi dir="ltr">{result.requestId}</bdi></> : null}
          </span>
        </p>
      ) : null}

      <div className="contact-send">
        <Button
          type="submit" id="c-submit" loading={sending} disabled={sending}
          aria-disabled={!ready && !sending ? true : undefined}
          aria-describedby={sendNote ? 'c-send-note' : undefined}
        >
          {sending ? c.sending : c.send} <Icon name="send" />
        </Button>
        {sendNote ? <p className="contact-send-note" id="c-send-note">{sendNote}</p> : null}
      </div>
    </form>
  );
}
