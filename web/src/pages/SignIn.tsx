import { useEffect, useRef, useState } from 'react';
import { Link, Navigate, useNavigate, useSearchParams } from 'react-router-dom';
import { AuthAlert } from '@/components/auth/AuthAlert';
import { FieldNote } from '@/components/auth/FieldNote';
import { GoogleButton } from '@/components/auth/GoogleButton';
import { PasswordField } from '@/components/auth/PasswordField';
import { Button } from '@/components/ui/Button';
import { describeProblem, googleNotice, useAuthCopy } from '@/data/auth';
import { useAuthExtra } from '@/data/authExtra';
import { useGoogleAvailable } from '@/hooks/useGoogle';
import { useLocale } from '@/hooks/useLocale';
import { usePageTitle } from '@/hooks/usePageTitle';
import { useSessionState } from '@/hooks/useSession';
import { AUTH_API, AUTH_METHOD, authApi, challenge, isEmailAddress, safeNext, sendCode } from '@/services/auth';
import type { AuthProblem } from '@/services/auth';
import { session } from '@/services/session';
import { welcome } from '@/services/welcome';

/**
 * Sign in: an email address and a password, or Google.
 *
 * Which form shows depends on the server (services/auth.ts, AUTH_METHOD):
 *   password  email + password. Posts only once Codex publishes the
 *             password endpoints (VITE_PASSWORD_AUTH); in the static
 *             preview it sends nothing, clears the password and says so.
 *   code      the server's current sign-in: an emailed eight-digit code,
 *             checked on /verify-email.
 * Errors appear once a field has been left or the form sent, and the
 * button is guarded while a request is out.
 */
export default function SignIn() {
  const t = useAuthCopy();
  const x = useAuthExtra();
  const lang = useLocale();
  usePageTitle(t.signIn.title);
  const navigate = useNavigate();
  const [params] = useSearchParams();
  const state = useSessionState();
  const next = safeNext(params.get('next'));
  const google = useGoogleAvailable();
  const password = AUTH_METHOD === 'password';

  const pending = challenge.get();
  const [email, setEmail] = useState(() => params.get('email') ?? pending?.email ?? '');
  const [secret, setSecret] = useState('');
  const [left, setLeft] = useState<{ email?: boolean; secret?: boolean }>({});
  const [tried, setTried] = useState(false);
  const [refused, setRefused] = useState(false);
  const [problem, setProblem] = useState<AuthProblem | null>(null);
  const [preview, setPreview] = useState(false);
  const [busy, setBusy] = useState(false);
  const [googleBusy, setGoogleBusy] = useState(false);
  const inFlight = useRef(false);
  const emailRef = useRef<HTMLInputElement>(null);
  const secretRef = useRef<HTMLInputElement>(null);
  const alertRef = useRef<HTMLDivElement>(null);

  /* the code page is next in the code flow: fetch it while the address is
     typed, so the button does not stall on a download */
  useEffect(() => { if (!password) void import('@/pages/VerifyEmail'); }, [password]);

  /* already signed in: straight on (unless the server asked for a fresh sign-in) */
  if (state.status === 'in' && !inFlight.current && params.get('reauth') !== '1') return <Navigate to={next} replace />;

  const badEmail = !isEmailAddress(email);
  const showBadEmail = refused || (badEmail && (tried || (Boolean(left.email) && email.trim() !== '')));
  const badSecret = password && secret === '';
  const showBadSecret = badSecret && tried;
  const googleSaid = googleNotice(params.get('google'), t);
  const notice = params.get('reauth') === '1' ? t.signIn.reauth
    : params.get('expired') === '1' ? t.signIn.expired
    : params.get('out') === '1' ? t.signIn.signedOut : null;

  const showProblem = (p: AuthProblem) => {
    setProblem(p);
    window.requestAnimationFrame(() => alertRef.current?.focus());
  };

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (inFlight.current) return;
    setTried(true);
    setPreview(false);
    if (badEmail) { emailRef.current?.focus(); return; }
    if (badSecret) { secretRef.current?.focus(); return; }
    const address = email.trim();

    if (password && !AUTH_API) {
      /* the static preview: nothing leaves the page, and the password is
         dropped at once rather than kept in the form */
      setSecret('');
      setTried(false);
      setProblem(null);
      setPreview(true);
      return;
    }

    inFlight.current = true;
    setBusy(true);
    setProblem(null);
    if (password) {
      const r = await session.withPassword(address, secret);
      inFlight.current = false;
      setBusy(false);
      if (r.ok) { welcome.arm(); navigate(next, { replace: true }); return; }
      if (r.problem.kind === 'invalid') { setRefused(true); emailRef.current?.focus(); return; }
      showProblem(r.problem);
      return;
    }

    const r = await sendCode(address);
    inFlight.current = false;
    setBusy(false);
    if (!r.ok) {
      if (r.problem.kind === 'invalid') { setRefused(true); emailRef.current?.focus(); return; }
      showProblem(r.problem);
      return;
    }
    const now = Date.now();
    challenge.set({
      id: r.data.challengeId, email: address, mode: 'signin', sentAt: now,
      expiresAt: now + r.data.expiresIn * 1000, tries: 0, next, preview: r.preview,
    });
    navigate('/verify-email');
  };

  const startGoogle = async () => {
    setGoogleBusy(true);
    setProblem(null);
    const r = await authApi.googleStart({ intent: 'login' });
    if (r.ok) { window.location.assign(r.data); return; }
    setGoogleBusy(false);
    showProblem(r.problem);
  };

  const explore = () => {
    if (!session.enterPreview({ email: email.trim() })) return;
    welcome.arm();
    navigate(next, { replace: true });
  };

  const said = problem ? describeProblem(problem, t, lang) : null;
  const signUpTo = `/register${next !== '/path' ? `?next=${encodeURIComponent(next)}` : ''}`;

  return (
    <>
      <h1 className="auth-head">{t.signIn.head}</h1>
      <p className="auth-lead">{t.signIn.lead}</p>

      <form className="auth-fields" noValidate onSubmit={submit} aria-busy={busy || undefined}>
        {notice ? <AuthAlert tone="info">{notice}</AuthAlert> : null}
        {googleSaid ? <AuthAlert tone={googleSaid.tone}>{googleSaid.text}</AuthAlert> : null}
        {said ? <AuthAlert ref={alertRef} detail={said.detail}>{said.text}</AuthAlert> : null}
        {preview ? (
          <AuthAlert tone="info" actions={<Button variant="ghost" size="sm" onClick={explore}>{x.preview.go}</Button>}>
            {x.preview.signIn}
          </AuthAlert>
        ) : null}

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
            autoComplete={password ? 'username' : 'email'}
            autoCapitalize="off"
            spellCheck={false}
            required
            maxLength={254}
            placeholder="name@example.com"
            value={email}
            aria-invalid={showBadEmail || undefined}
            aria-describedby="email-note"
            onChange={e => { setEmail(e.target.value); setRefused(false); }}
            onBlur={() => setLeft(l => ({ ...l, email: true }))}
          />
          <FieldNote id="email-note" hint={password ? null : t.signIn.hint} error={t.badEmail} showError={showBadEmail} />
        </div>

        {password ? (
          <PasswordField
            id="password"
            label={x.password.label}
            value={secret}
            onChange={v => setSecret(v)}
            onBlur={() => setLeft(l => ({ ...l, secret: true }))}
            autoComplete="current-password"
            invalid={showBadSecret}
            describedBy="password-note"
            inputRef={secretRef}
            showLabel={x.password.show}
            hideLabel={x.password.hide}
            aside={<Link className="auth-link auth-forgot" to="/forgot-password">{x.password.forgot}</Link>}
          >
            <FieldNote id="password-note" hint={null} error={x.password.empty} showError={showBadSecret} />
          </PasswordField>
        ) : null}

        <Button className="auth-submit" type="submit" block loading={busy} aria-disabled={busy || undefined}>
          {password ? x.signIn.submit : t.signIn.submit}
        </Button>

        <div className="auth-sep">{t.or}</div>

        <GoogleButton
          label={t.google.cta}
          busyLabel={t.google.busy}
          available={google === true}
          busy={googleBusy}
          describedBy={google === false ? 'google-note' : undefined}
          onClick={() => { void startGoogle(); }}
        />
        {google === false ? <p className="auth-note" id="google-note">{t.google.off}</p> : null}
      </form>

      <div className="auth-foot">
        <p>{x.signIn.noAccount} <Link className="auth-link-strong" to={signUpTo}>{x.signIn.signUp}</Link></p>
        {password ? null : <p><Link className="auth-link" to="/sign-in-help">{t.signIn.help}</Link></p>}
      </div>
    </>
  );
}
