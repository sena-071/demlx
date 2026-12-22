import { useEffect, useRef, useState } from 'react';
import { useTheme } from '@/app/ThemeProvider';
import { Button } from '@/components/ui/Button';
import { Icon } from '@/components/ui/Icon';
import { Reveal } from '@/components/ui/Reveal';
import { PHONE, useSiteCopy } from '@/data/siteCopy';
import { CONTACT_SOCIALS } from '@/data/socials';
import { useCopy, useLocale } from '@/hooks/useLocale';
import { isEmail } from '@/lib/format';
import { openCookieSettings, consent as consentStore, useConsent } from '@/services/consent';
import { CONTACT_ENABLED, CONTACT_LIMITS, RECAPTCHA_SITE_KEY, sendContact } from '@/services/contact';
import type { ContactResult } from '@/services/contact';
import { loadRecaptcha } from '@/services/recaptcha';

/* ============================================================
   DEMLX — contact: the ways to reach us beside a three-field form, both
   set straight on the page (styles/home-refine.css), no card behind them.

   The form sends only through the real server (services/contact.ts) and
   only after Google reCAPTCHA has been ticked; it reports exactly what the
   server answered. Until the build switches it on, it is visible but
   cannot send, and says so. Nothing typed is ever stored.
   ============================================================ */

/* the address is not in the code: it comes from the build, and is linked
   only once its mailbox is confirmed to receive mail */
const EMAIL = (import.meta.env.VITE_CONTACT_EMAIL ?? '').trim();
const EMAIL_LIVE = EMAIL !== '' && import.meta.env.VITE_CONTACT_EMAIL_LIVE === 'on';

type Field = 'name' | 'email' | 'message';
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
      <div className="wrap contact-grid">
        <Reveal className="contact-aside">
          <p className="spec">{t.contact.spec}</p>
          <h2>{t.contact.head}</h2>
          <p className="contact-lead">{t.contact.lead}</p>

          <dl className="contact-list">
            <div>
              <dt><Icon name="mail" />{c.emailLabel}</dt>
              <dd>
                {EMAIL_LIVE ? <a href={`mailto:${EMAIL}`} dir="ltr">{EMAIL}</a>
                  : EMAIL ? <><bdi dir="ltr">{EMAIL}</bdi> <span className="contact-tag">{c.emailPending}</span></>
                    : <span className="contact-soon">{c.emailSoon}</span>}
              </dd>
            </div>
            <div>
              <dt><Icon name="phone" />{c.phoneLabel}</dt>
              <dd><a href={`tel:${PHONE.tel}`} dir="ltr">{PHONE.display}</a></dd>
            </div>
            <div>
              <dt><Icon name="pin" />{c.locationLabel}</dt>
              <dd>{c.location}</dd>
            </div>
            <div>
              <dt><Icon name="nodes" />{c.followLabel}</dt>
              <dd>
                <ul className="contact-socials">
                  {CONTACT_SOCIALS.map(s => (
                    <li key={s.name}>
                      {s.url ? (
                        <a className="ibtn" href={s.url} target="_blank" rel="noopener noreferrer" aria-label={`DEMLX on ${s.name}`}>
                          <Icon name={s.icon} />
                        </a>
                      ) : (
                        <span className="ibtn is-pending" role="img" aria-label={`${s.name}: ${c.linkSoon}`} title={`${s.name}: ${c.linkSoon}`}>
                          <Icon name={s.icon} />
                        </span>
                      )}
                    </li>
                  ))}
                </ul>
                {CONTACT_SOCIALS.some(s => !s.url) ? <p className="contact-note">{c.followPending}</p> : null}
              </dd>
            </div>
          </dl>
        </Reveal>

        <ContactForm />
      </div>
    </section>
  );
}

type Phase = 'idle' | 'sending' | 'sent';

function ContactForm() {
  const c = useSiteCopy().contact;
  const lang = useLocale();
  const { theme } = useTheme();
  const allowed = useConsent().recaptcha;

  const [values, setValues] = useState(EMPTY);
  const [errors, setErrors] = useState<Partial<Record<Field, boolean>>>({});
  const [alert, setAlert] = useState(false);
  const [phase, setPhase] = useState<Phase>('idle');
  const [result, setResult] = useState<Exclude<ContactResult, { ok: true }> | null>(null);
  const [until, setUntil] = useState(0);
  const [now, setNow] = useState(() => Date.now());
  const [captcha, setCaptcha] = useState<'idle' | 'loading' | 'ready' | 'failed'>('idle');
  const [token, setToken] = useState('');
  const [flag, setFlag] = useState<'missing' | 'expired' | 'failed' | null>(null);
  const [near, setNear] = useState(false);
  const [attempt, setAttempt] = useState(0);

  const form = useRef<HTMLFormElement>(null);
  const slot = useRef<HTMLDivElement>(null);
  const widget = useRef<number | null>(null);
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

  /* load Google's script only when it can be used: switched on, allowed,
     and the form about to be seen */
  useEffect(() => {
    if (!CONTACT_ENABLED || near) return;
    const el = form.current;
    if (!el) return;
    const io = new IntersectionObserver(([e]) => { if (e.isIntersecting) setNear(true); }, { rootMargin: '600px 0px' });
    io.observe(el);
    return () => io.disconnect();
  }, [near]);

  // drawn while the form is open; sending does not redraw it, a sent form drops it
  const open = phase !== 'sent';
  useEffect(() => {
    if (!CONTACT_ENABLED || !allowed || !near || !open) return;
    let live = true;
    setCaptcha('loading');
    setToken('');
    loadRecaptcha(lang).then(g => {
      const host = slot.current;
      if (!live || !host) return;
      host.replaceChildren();
      const target = document.createElement('div');
      host.appendChild(target);
      widget.current = g.render(target, {
        sitekey: RECAPTCHA_SITE_KEY,
        // the normal widget is 304px wide; narrower phones get Google's compact one
        size: host.clientWidth < 304 ? 'compact' : 'normal',
        theme: theme === 'light' ? 'light' : 'dark',
        callback: (v: string) => { setToken(v); setFlag(null); },
        'expired-callback': () => { setToken(''); setFlag('expired'); },
        'error-callback': () => { setToken(''); setCaptcha('failed'); },
      });
      setCaptcha('ready');
    }).catch(() => { if (live) setCaptcha('failed'); });
    return () => { live = false; widget.current = null; slot.current?.replaceChildren(); };
    // the widget is drawn again for a new theme or language, or after a retry
  }, [allowed, near, theme, lang, attempt, open]);

  /* the cooldown after "too many messages" counts down to zero */
  useEffect(() => {
    if (until <= now) return;
    const id = window.setInterval(() => setNow(Date.now()), 1000);
    return () => window.clearInterval(id);
  }, [until, now]);
  const wait = Math.max(0, Math.ceil((until - now) / 1000));

  const resetCaptcha = () => {
    setToken('');
    if (widget.current !== null) {
      try { window.grecaptcha?.reset(widget.current); } catch { /* widget already gone */ }
    }
  };

  const set = (f: Field, v: string) => {
    setValues(cur => ({ ...cur, [f]: v }));
    if (errors[f] && VALID[f](v)) setErrors(e => ({ ...e, [f]: false }));
  };
  const leave = (f: Field) => {
    if (!values[f].trim()) { setErrors(e => ({ ...e, [f]: false })); return; }
    setErrors(e => ({ ...e, [f]: !VALID[f](values[f]) }));
  };

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!CONTACT_ENABLED || busy.current || wait > 0) return;
    const next: Partial<Record<Field, boolean>> = {};
    (Object.keys(VALID) as Field[]).forEach(f => { next[f] = !VALID[f](values[f]); });
    setErrors(next);
    const firstBad = (Object.keys(VALID) as Field[]).find(f => next[f]);
    if (firstBad) {
      setAlert(true);
      document.getElementById(fieldId(firstBad))?.focus();
      return;
    }
    setAlert(false);
    if (!token) {
      setFlag('missing');
      slot.current?.closest<HTMLElement>('.captcha')?.focus();
      return;
    }
    busy.current = true;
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
    // a token is good for one check only: every failure needs a new tick
    setPhase('idle');
    resetCaptcha();
    if (r.kind === 'captcha') setFlag('failed');
    else if (r.kind === 'captcha-expired') setFlag('expired');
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
    captcha: c.captchaFailed, 'captcha-expired': c.captchaExpired,
  } as const)[result.kind] : '';
  const captchaNote = flag === 'missing' ? c.captchaMissing : flag === 'expired' ? c.captchaExpired : flag === 'failed' ? c.captchaFailed : '';
  const sending = phase === 'sending';

  return (
    <form className="contact-form" ref={form} noValidate onSubmit={submit} aria-label={c.formLabel} aria-busy={sending || undefined}>
      {!CONTACT_ENABLED ? (
        <p className="contact-off" role="note">
          <Icon name="alert" />
          <span><b>{c.offTitle}</b> {c.offBody} <a href={`tel:${PHONE.tel}`} dir="ltr">{PHONE.display}</a></span>
        </p>
      ) : null}

      <div className="alert" role="alert" hidden={!alert}>
        <Icon name="alert" />
        <div><b>{c.alertTitle}</b> <span>{c.alertBody}</span></div>
      </div>

      <fieldset className="contact-fields" disabled={!CONTACT_ENABLED || sending}>
        <div className="field">
          <label className="label" htmlFor={fieldId('name')}>{c.name}</label>
          <input
            className="input" id={fieldId('name')} name="name" type="text" autoComplete="name"
            placeholder={c.namePh} required minLength={CONTACT_LIMITS.name[0]} maxLength={CONTACT_LIMITS.name[1]}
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
            placeholder={c.emailPh} required maxLength={CONTACT_LIMITS.email[1]}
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
            placeholder={c.messagePh} required minLength={CONTACT_LIMITS.message[0]} maxLength={CONTACT_LIMITS.message[1]}
            value={values.message} aria-invalid={errors.message || undefined}
            aria-describedby={`c-message-count${errors.message ? ' c-message-err' : ''}`}
            onChange={e => set('message', e.target.value)} onBlur={() => leave('message')}
          />
          <span className="contact-count" id="c-message-count">
            <bdi dir="ltr">{values.message.length.toLocaleString(lang)} / {CONTACT_LIMITS.message[1].toLocaleString(lang)}</bdi>
          </span>
          {errors.message ? <span className="err" id="c-message-err"><Icon name="alert" /><span>{messages.message}</span></span> : null}
        </div>
      </fieldset>

      {/* Google's own checkbox, never an imitation of it */}
      <div className="captcha" tabIndex={-1} aria-label={c.captchaLabel} role="group">
        {!CONTACT_ENABLED ? (
          <p className="captcha-off">{c.captchaLabel} · Google reCAPTCHA</p>
        ) : !allowed ? (
          <div className="captcha-ask">
            <p>{c.captchaConsent}</p>
            <div className="captcha-acts">
              <Button variant="ghost" size="sm" onClick={() => consentStore.set({ recaptcha: true })}>{c.captchaAllow}</Button>
              <button type="button" className="contact-textbtn" onClick={openCookieSettings}>{c.captchaSettings}</button>
            </div>
          </div>
        ) : (
          <>
            <div className="captcha-slot" ref={slot} />
            {captcha === 'loading' ? <p className="captcha-msg">{c.captchaLoading}</p> : null}
            {captcha === 'failed' ? (
              <p className="captcha-msg is-bad">
                {c.captchaLoadFailed}{' '}
                <button type="button" className="contact-textbtn" onClick={() => setAttempt(a => a + 1)}>{c.captchaRetry}</button>
              </p>
            ) : null}
          </>
        )}
        {captchaNote ? <p className="err" role="alert"><Icon name="alert" /><span>{captchaNote}</span></p> : null}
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
        <Button type="submit" id="c-submit" loading={sending} disabled={!CONTACT_ENABLED || sending || wait > 0}>
          {sending ? c.sending : c.send} <Icon name="send" />
        </Button>
      </div>
    </form>
  );
}
