import { useEffect, useRef, useState } from 'react';
import { Link, Navigate, useNavigate, useSearchParams } from 'react-router-dom';
import { AuthAlert } from '@/components/auth/AuthAlert';
import { GoogleButton } from '@/components/auth/GoogleButton';
import { Button } from '@/components/ui/Button';
import { FieldNote } from '@/components/auth/FieldNote';
import { Icon } from '@/components/ui/Icon';
import { describeProblem, googleNotice, useAuthCopy } from '@/data/auth';
import { usePageTitle } from '@/hooks/usePageTitle';
import { useLocale } from '@/hooks/useLocale';
import { useSessionState } from '@/hooks/useSession';
import { GOOGLE_AUTH, challenge, googleStartUrl, isEmailAddress, safeNext, sendCode } from '@/services/auth';
import type { AuthProblem } from '@/services/auth';

/**
 * Sign in. DEMLX has no passwords (services/auth.ts): the learner gives
 * an address, the server emails an eight-digit code, and /verify-email
 * takes it from there. Errors appear only once a field has been left or
 * the form sent, and the button is guarded while a request is out.
 */
export default function SignIn() {
  const t = useAuthCopy();
  const lang = useLocale();
  usePageTitle(t.signIn.title);
  const navigate = useNavigate();
  const [params] = useSearchParams();
  const state = useSessionState();
  const next = safeNext(params.get('next'));

  const pending = challenge.get();
  const [email, setEmail] = useState(() => params.get('email') ?? pending?.email ?? '');
  const [left, setLeft] = useState(false);
  const [tried, setTried] = useState(false);
  const [refused, setRefused] = useState(false);
  const [problem, setProblem] = useState<AuthProblem | null>(null);
  const [busy, setBusy] = useState(false);
  const [googleBusy, setGoogleBusy] = useState(false);
  const inFlight = useRef(false);
  const emailRef = useRef<HTMLInputElement>(null);
  const alertRef = useRef<HTMLDivElement>(null);

  /* the code page is next: fetch it while the address is being typed, so
     the button does not stall on a download after the server has answered */
  useEffect(() => { void import('@/pages/VerifyEmail'); }, []);

  /* already signed in: straight on (unless the server asked for a fresh sign-in) */
  if (state.status === 'in' && !inFlight.current && params.get('reauth') !== '1') return <Navigate to={next} replace />;

  const bad = !isEmailAddress(email);
  const showBad = refused || (bad && (tried || (left && email.trim() !== '')));
  const google = googleNotice(params.get('google'), t);
  const notice = params.get('reauth') === '1' ? t.signIn.reauth
    : params.get('expired') === '1' ? t.signIn.expired
    : params.get('out') === '1' ? t.signIn.signedOut : null;

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (inFlight.current) return;
    setTried(true);
    if (bad) { emailRef.current?.focus(); return; }
    inFlight.current = true;
    setBusy(true);
    setProblem(null);
    const address = email.trim();
    const r = await sendCode(address);
    inFlight.current = false;
    setBusy(false);
    if (!r.ok) {
      if (r.problem.kind === 'invalid') { setRefused(true); emailRef.current?.focus(); return; }
      setProblem(r.problem);
      window.requestAnimationFrame(() => alertRef.current?.focus());
      return;
    }
    const now = Date.now();
    challenge.set({
      id: r.data.challengeId, email: address, mode: 'signin', sentAt: now,
      expiresAt: now + r.data.expiresIn * 1000, tries: 0, next, preview: r.preview,
    });
    navigate('/verify-email');
  };

  const said = problem ? describeProblem(problem, t, lang) : null;

  return (
    <>
      <h1 className="auth-head">{t.signIn.head}</h1>
      <p className="auth-lead">{t.signIn.lead}</p>

      <form className="auth-fields" noValidate onSubmit={submit} aria-busy={busy || undefined}>
        {notice ? <AuthAlert tone="info">{notice}</AuthAlert> : null}
        {google ? <AuthAlert tone={google.tone}>{google.text}</AuthAlert> : null}
        {said ? <AuthAlert ref={alertRef} detail={said.detail}>{said.text}</AuthAlert> : null}

        <label className="field" htmlFor="email">
          <span className="label">{t.email}</span>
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
            onChange={e => { setEmail(e.target.value); setRefused(false); }}
            onBlur={() => setLeft(true)}
          />
          <FieldNote id="email-note" hint={t.signIn.hint} error={t.badEmail} showError={showBad} />
        </label>

        <Button className="auth-submit" type="submit" block loading={busy} aria-disabled={busy || undefined}>
          <span>{t.signIn.submit}</span>
          <span className="auth-submit-go" aria-hidden="true"><Icon name="arrow" /></span>
        </Button>

        <div className="auth-sep">{t.or}</div>

        <GoogleButton
          label={t.google.cta}
          busyLabel={t.google.busy}
          available={GOOGLE_AUTH}
          busy={googleBusy}
          describedBy={GOOGLE_AUTH ? undefined : 'google-note'}
          onClick={() => { setGoogleBusy(true); window.location.assign(googleStartUrl('signin', next)); }}
        />
        {GOOGLE_AUTH ? null : <p className="auth-note" id="google-note">{t.google.off}</p>}
      </form>

      <div className="auth-foot">
        <p>{t.signIn.newHere} <Link className="auth-link-strong" to={`/register${next !== '/path' ? `?next=${encodeURIComponent(next)}` : ''}`}>{t.signIn.create}</Link></p>
        <p><Link className="auth-link" to="/sign-in-help">{t.signIn.help}</Link></p>
      </div>
    </>
  );
}
