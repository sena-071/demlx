import { useEffect, useRef, useState } from 'react';
import { Link, Navigate, useSearchParams } from 'react-router-dom';
import { AuthAlert } from '@/components/auth/AuthAlert';
import { FieldNote } from '@/components/auth/FieldNote';
import { PasswordField } from '@/components/auth/PasswordField';
import { PasswordRules } from '@/components/auth/PasswordRules';
import { Button, LinkButton } from '@/components/ui/Button';
import { Icon } from '@/components/ui/Icon';
import { describeProblem, fill, useAuthCopy } from '@/data/auth';
import { useAuthExtra } from '@/data/authExtra';
import { useLocale } from '@/hooks/useLocale';
import { usePageTitle } from '@/hooks/usePageTitle';
import { AUTH_API, AUTH_METHOD, PASSWORD_MIN, passwordApi, passwordRules } from '@/services/auth';
import type { AuthProblem } from '@/services/auth';

type Phase = 'form' | 'done' | 'expired';

/* the link's token: long, URL-safe; anything else is not a link we sent */
const TOKEN = /^[A-Za-z0-9_-]{16,512}$/;

/**
 * Reset password, from the link in the email (/reset-password?token=...).
 * A new password chosen twice, with the rule shown as it is met. An
 * incomplete link, and one the server says is spent or expired, each get
 * their own screen with a way to ask for a new one. Success is only shown
 * after the server's 204. The token is read from the address once and the
 * address bar cleaned, so it does not linger in history or a screenshot.
 */
export default function ResetPassword() {
  const t = useAuthCopy();
  const x = useAuthExtra();
  const lang = useLocale();
  const [params] = useSearchParams();
  const [token] = useState(() => params.get('token') ?? '');
  const [phase, setPhase] = useState<Phase>('form');
  usePageTitle(x.reset.title);
  const [secret, setSecret] = useState('');
  const [confirm, setConfirm] = useState('');
  const [left, setLeft] = useState<{ password?: boolean; confirm?: boolean }>({});
  const [tried, setTried] = useState(false);
  const [problem, setProblem] = useState<AuthProblem | null>(null);
  const [preview, setPreview] = useState(false);
  const [busy, setBusy] = useState(false);
  const inFlight = useRef(false);
  const passRef = useRef<HTMLInputElement>(null);
  const confirmRef = useRef<HTMLInputElement>(null);
  const alertRef = useRef<HTMLDivElement>(null);
  const headRef = useRef<HTMLHeadingElement>(null);

  /* the token stays in memory, not in the address bar */
  useEffect(() => {
    if (params.has('token')) window.history.replaceState(window.history.state, '', window.location.pathname);
  }, [params]);
  useEffect(() => { if (phase !== 'form') headRef.current?.focus(); }, [phase]);

  if (AUTH_METHOD === 'code') return <Navigate to="/sign-in-help" replace />;

  const linkOk = TOKEN.test(token);
  if (!linkOk || phase === 'expired') {
    const missing = !linkOk;
    return (
      <>
        <span className="auth-done-mark is-warn" aria-hidden="true"><Icon name="alert" /></span>
        <h1 className="auth-head" ref={headRef} tabIndex={-1}>{missing ? x.reset.missingHead : x.reset.expiredHead}</h1>
        <p className="auth-lead">{missing ? x.reset.missingLead : x.reset.expiredLead}</p>
        <div className="auth-fields">
          <LinkButton to="/forgot-password" className="auth-submit" block>{x.reset.newLink}</LinkButton>
        </div>
        <div className="auth-foot">
          <p><Link className="auth-link" to="/login">{x.forgot.back}</Link></p>
        </div>
      </>
    );
  }

  if (phase === 'done') {
    return (
      <div className="auth-done" role="status">
        <span className="auth-done-mark" aria-hidden="true"><Icon name="check" /></span>
        <h1 className="auth-head" ref={headRef} tabIndex={-1}>{x.reset.doneHead}</h1>
        <p className="auth-lead">{x.reset.doneLead}</p>
        <div className="auth-fields">
          <LinkButton to="/login" className="auth-submit" block>{x.reset.signIn}</LinkButton>
        </div>
      </div>
    );
  }

  const rules = passwordRules(secret);
  const badPass = !(rules.length && rules.notEmail);
  const badConfirm = confirm === '' || confirm !== secret;
  const showPass = badPass && (tried || (Boolean(left.password) && secret !== ''));
  const showConfirm = badConfirm && (tried || (Boolean(left.confirm) && confirm !== ''));

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (inFlight.current) return;
    setTried(true);
    setPreview(false);
    if (badPass) { passRef.current?.focus(); return; }
    if (badConfirm) { confirmRef.current?.focus(); return; }
    if (!AUTH_API) {
      setSecret('');
      setConfirm('');
      setTried(false);
      setPreview(true);
      return;
    }
    inFlight.current = true;
    setBusy(true);
    setProblem(null);
    const r = await passwordApi.reset(token, secret);
    inFlight.current = false;
    setBusy(false);
    if (r.ok) { setSecret(''); setConfirm(''); setPhase('done'); return; }
    if (r.problem.kind === 'link') { setPhase('expired'); return; }
    setProblem(r.problem);
    window.requestAnimationFrame(() => alertRef.current?.focus());
  };

  const said = problem ? describeProblem(problem, t, lang) : null;
  return (
    <>
      <h1 className="auth-head">{x.reset.head}</h1>
      <p className="auth-lead">{x.reset.lead}</p>
      <form className="auth-fields" noValidate onSubmit={submit} aria-busy={busy || undefined}>
        {said ? <AuthAlert ref={alertRef} detail={said.detail}>{said.text}</AuthAlert> : null}
        {preview ? <AuthAlert tone="info">{x.preview.reset}</AuthAlert> : null}
        <PasswordField
          id="password"
          label={x.reset.newLabel}
          value={secret}
          onChange={setSecret}
          onBlur={() => setLeft(l => ({ ...l, password: true }))}
          autoComplete="new-password"
          invalid={showPass}
          describedBy="password-rules password-note"
          inputRef={passRef}
          showLabel={x.password.show}
          hideLabel={x.password.hide}
        >
          <PasswordRules id="password-rules" password={secret} email="" />
          {showPass ? <FieldNote id="password-note" error={fill(x.password.weak, { n: PASSWORD_MIN })} showError /> : <span id="password-note" hidden />}
        </PasswordField>
        <PasswordField
          id="confirm"
          label={x.password.confirm}
          value={confirm}
          onChange={setConfirm}
          onBlur={() => setLeft(l => ({ ...l, confirm: true }))}
          autoComplete="new-password"
          invalid={showConfirm}
          describedBy="confirm-note"
          inputRef={confirmRef}
          showLabel={x.password.show}
          hideLabel={x.password.hide}
        >
          <FieldNote id="confirm-note" error={confirm === '' ? x.password.confirmEmpty : x.password.mismatch} showError={showConfirm} />
        </PasswordField>
        <Button className="auth-submit" type="submit" block loading={busy} aria-disabled={busy || undefined}>
          {x.reset.submit}
        </Button>
      </form>
      <div className="auth-foot">
        <p><Link className="auth-link" to="/login">{x.forgot.back}</Link></p>
      </div>
    </>
  );
}
