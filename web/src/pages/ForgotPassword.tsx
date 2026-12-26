import { useEffect, useRef, useState } from 'react';
import { Link, Navigate } from 'react-router-dom';
import { AuthAlert } from '@/components/auth/AuthAlert';
import { FieldNote } from '@/components/auth/FieldNote';
import { Fill } from '@/components/auth/Fill';
import { TurnstileCheck } from '@/components/auth/TurnstileCheck';
import { Button } from '@/components/ui/Button';
import { Icon } from '@/components/ui/Icon';
import { clock, describeProblem, fill, useAuthCopy } from '@/data/auth';
import { useAuthExtra } from '@/data/authExtra';
import { EMAIL } from '@/data/site';
import { useLocale } from '@/hooks/useLocale';
import { usePageTitle } from '@/hooks/usePageTitle';
import { useTurnstile } from '@/hooks/useTurnstile';
import { AUTH_API, AUTH_METHOD, RESEND_AFTER_MS, isEmailAddress, maskEmail, passwordApi } from '@/services/auth';
import type { AuthProblem } from '@/services/auth';

/**
 * Forgot password: an address and Cloudflare's human check, then a
 * confirmation that never says whether an account exists ("if there is
 * one, a link is on its way"), with a wait before another link can be
 * asked for. Only the server's 202 shows that confirmation; the static
 * preview shows it labelled as a preview, with no email sent.
 * Where sign-in is by emailed code there is no password to forget, and
 * this address leads to the sign-in help.
 */
export default function ForgotPassword() {
  const t = useAuthCopy();
  const x = useAuthExtra();
  const lang = useLocale();
  const [sentTo, setSentTo] = useState<{ email: string; at: number } | null>(null);
  /* the static preview sends nothing: it says so on the form, and never
     shows the "check your email" screen */
  const [previewNote, setPreviewNote] = useState(false);
  usePageTitle(sentTo ? x.forgot.sentTitle : x.forgot.title);
  const check = useTurnstile('password_reset', AUTH_API && !sentTo && AUTH_METHOD === 'password');
  const [email, setEmail] = useState('');
  const [left, setLeft] = useState(false);
  const [tried, setTried] = useState(false);
  const [checkFlag, setCheckFlag] = useState(false);
  const [problem, setProblem] = useState<AuthProblem | null>(null);
  const [busy, setBusy] = useState(false);
  const [now, setNow] = useState(() => Date.now());
  const inFlight = useRef(false);
  const emailRef = useRef<HTMLInputElement>(null);
  const alertRef = useRef<HTMLDivElement>(null);
  const headRef = useRef<HTMLHeadingElement>(null);

  useEffect(() => {
    if (!sentTo) return;
    headRef.current?.focus();
    const id = window.setInterval(() => setNow(Date.now()), 1000);
    return () => window.clearInterval(id);
  }, [sentTo]);

  if (AUTH_METHOD === 'code') return <Navigate to="/sign-in-help" replace />;

  const bad = !isEmailAddress(email);
  const showBad = bad && (tried || (left && email.trim() !== ''));

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (inFlight.current) return;
    setTried(true);
    if (bad) { emailRef.current?.focus(); return; }
    const address = email.trim();
    if (!AUTH_API) { setPreviewNote(true); window.requestAnimationFrame(() => alertRef.current?.focus()); return; }
    if (!check.token) { setCheckFlag(true); return; }
    inFlight.current = true;
    setBusy(true);
    setProblem(null);
    const r = await passwordApi.forgot(address, check.token);
    inFlight.current = false;
    setBusy(false);
    setCheckFlag(false);
    check.reset();
    if (!r.ok) {
      setProblem(r.problem);
      window.requestAnimationFrame(() => alertRef.current?.focus());
      return;
    }
    setSentTo({ email: address, at: Date.now() });
  };

  if (sentTo) {
    const wait = sentTo.at + RESEND_AFTER_MS - now;
    return (
      <>
        <span className="auth-done-mark is-mail" aria-hidden="true"><Icon name="mail" /></span>
        <h1 className="auth-head" ref={headRef} tabIndex={-1}>{x.forgot.sentHead}</h1>
        <p className="auth-lead"><Fill text={x.forgot.sentLead} values={{ email: maskEmail(sentTo.email) }} /></p>
        <div className="auth-fields">
          <p className="auth-note is-start"><Fill text={x.forgot.sentNote} values={{ sender: EMAIL.noreply }} /></p>
        </div>
        <div className="auth-foot">
          <p className="auth-resend">
            {wait > 0 ? fill(x.forgot.resendIn, { time: clock(wait) }) : (
              <button type="button" className="auth-link auth-linkbtn" onClick={() => { setEmail(sentTo.email); setSentTo(null); }}>
                {x.forgot.resend}
              </button>
            )}
          </p>
          <p><button type="button" className="auth-link auth-linkbtn" onClick={() => { setEmail(''); setSentTo(null); }}>{x.forgot.change}</button></p>
          <p><Link className="auth-link-strong" to="/login">{x.forgot.back}</Link></p>
        </div>
      </>
    );
  }

  const said = problem ? describeProblem(problem, t, lang) : null;
  return (
    <>
      <h1 className="auth-head">{x.forgot.head}</h1>
      <p className="auth-lead">{x.forgot.lead}</p>
      <form className="auth-fields" noValidate onSubmit={submit} aria-busy={busy || undefined}>
        {said ? <AuthAlert ref={alertRef} detail={said.detail}>{said.text}</AuthAlert> : null}
        {previewNote && !said ? <AuthAlert ref={alertRef} tone="info">{x.preview.forgot}</AuthAlert> : null}
        <div className="field">
          <label className="label" htmlFor="email">{t.email}</label>
          <input
            ref={emailRef}
            className="input"
            id="email"
            name="email"
            type="email"
            dir="ltr"
            inputMode="email"
            autoComplete="email"
            autoCapitalize="off"
            spellCheck={false}
            required
            maxLength={254}
            placeholder="name@example.com"
            value={email}
            aria-invalid={showBad || undefined}
            aria-describedby="email-note"
            onChange={e => setEmail(e.target.value)}
            onBlur={() => setLeft(true)}
          />
          <FieldNote id="email-note" error={t.badEmail} showError={showBad} />
        </div>
        {AUTH_API ? <TurnstileCheck check={check} flagged={checkFlag} /> : null}
        <Button className="auth-submit" type="submit" block loading={busy} aria-disabled={busy || undefined}>
          {x.forgot.submit}
        </Button>
      </form>
      <div className="auth-foot">
        <p><Link className="auth-link-strong" to="/login">{x.forgot.back}</Link></p>
      </div>
    </>
  );
}
