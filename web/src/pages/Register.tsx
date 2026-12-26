import { useEffect, useRef, useState } from 'react';
import { Link, Navigate, useNavigate, useSearchParams } from 'react-router-dom';
import { AuthAlert } from '@/components/auth/AuthAlert';
import { FieldNote } from '@/components/auth/FieldNote';
import { GoogleButton } from '@/components/auth/GoogleButton';
import { PasswordField } from '@/components/auth/PasswordField';
import { PasswordRules } from '@/components/auth/PasswordRules';
import { TurnstileCheck } from '@/components/auth/TurnstileCheck';
import { Button } from '@/components/ui/Button';
import { describeProblem, fill, googleNotice, useAuthCopy } from '@/data/auth';
import { useAuthExtra } from '@/data/authExtra';
import { useGoogleAvailable } from '@/hooks/useGoogle';
import { useLocale } from '@/hooks/useLocale';
import { usePageTitle } from '@/hooks/usePageTitle';
import { useSessionState } from '@/hooks/useSession';
import { useTurnstile } from '@/hooks/useTurnstile';
import {
  AUTH_API, AUTH_METHOD, PASSWORD_MIN, authApi, challenge, isEmailAddress, isLearnerName,
  passwordApi, passwordRules, safeNext, sendCode,
} from '@/services/auth';
import type { AuthProblem } from '@/services/auth';
import { progress } from '@/services/progress';
import { session } from '@/services/session';
import { welcome } from '@/services/welcome';

type FieldKey = 'name' | 'email' | 'password' | 'confirm' | 'terms';

/**
 * Sign up: a name, an address, a password chosen twice and the terms, and
 * Cloudflare's human check. No phone, no payment, no plan to pick: DEMLX
 * is free for now.
 *
 * password  posts to the proposed register endpoint once the password
 *           switch is on; the address is then proven with a code on
 *           /verify-email. In the static preview nothing is sent.
 * code      the server's current way: no password; a code proves the
 *           address and creates the account on /verify-email, where the
 *           human check is taken, as the contract asks.
 * Google needs the terms accepted and a passed human check first.
 */
export default function Register() {
  const t = useAuthCopy();
  const x = useAuthExtra();
  const lang = useLocale();
  const password = AUTH_METHOD === 'password';
  usePageTitle(password ? x.signUp.title : t.register.title);
  const navigate = useNavigate();
  const [params] = useSearchParams();
  const state = useSessionState();
  const next = safeNext(params.get('next'));
  const google = useGoogleAvailable();
  /* Cloudflare's check guards what reaches the server; the static preview
     sends nothing, so it loads no check either */
  const needsCheck = AUTH_API && (password || google === true);
  const check = useTurnstile('register', needsCheck);

  const pending = challenge.get();
  const [name, setName] = useState(() => (pending?.mode === 'register' ? pending.name ?? '' : ''));
  const [email, setEmail] = useState(() => params.get('email') ?? pending?.email ?? '');
  const [secret, setSecret] = useState('');
  const [confirm, setConfirm] = useState('');
  const [terms, setTerms] = useState(false);
  const [left, setLeft] = useState<Partial<Record<FieldKey, boolean>>>({});
  const [tried, setTried] = useState(false);
  const [refused, setRefused] = useState(false);
  const [checkFlag, setCheckFlag] = useState(false);
  const [problem, setProblem] = useState<AuthProblem | null>(null);
  const [preview, setPreview] = useState(false);
  const [busy, setBusy] = useState(false);
  const [googleBusy, setGoogleBusy] = useState(false);
  /* the terms line names what the acceptance is for */
  const [termsFor, setTermsFor] = useState<'form' | 'google'>('form');
  const inFlight = useRef(false);
  const refs = {
    name: useRef<HTMLInputElement>(null),
    email: useRef<HTMLInputElement>(null),
    password: useRef<HTMLInputElement>(null),
    confirm: useRef<HTMLInputElement>(null),
    terms: useRef<HTMLInputElement>(null),
  };
  const alertRef = useRef<HTMLDivElement>(null);

  /* the code page is next: fetch it while the form is filled in */
  useEffect(() => { void import('@/pages/VerifyEmail'); }, []);

  if (state.status === 'in' && !inFlight.current) return <Navigate to={next} replace />;

  const rules = passwordRules(secret, email);
  const bad: Record<FieldKey, boolean> = {
    name: !isLearnerName(name),
    email: !isEmailAddress(email),
    password: password && !(rules.length && rules.notEmail),
    confirm: password && (confirm === '' || confirm !== secret),
    terms: !terms,
  };
  const show = (key: FieldKey, filled: boolean) => bad[key] && (tried || (Boolean(left[key]) && filled));
  const showName = show('name', name.trim() !== '');
  const showEmail = refused || show('email', email.trim() !== '');
  const showPassword = show('password', secret !== '');
  const showConfirm = show('confirm', confirm !== '');
  const showTerms = tried && bad.terms;
  const googleSaid = googleNotice(params.get('google'), t);
  const [termsBefore, termsLink, termsMid, privacyLink, termsAfter] = t.register.terms;
  const order: FieldKey[] = ['name', 'email', 'password', 'confirm', 'terms'];

  const showProblem = (p: AuthProblem) => {
    setProblem(p);
    window.requestAnimationFrame(() => alertRef.current?.focus());
  };

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (inFlight.current) return;
    setTried(true);
    setTermsFor('form');
    setPreview(false);
    const wrong = order.find(k => bad[k]);
    if (wrong) { refs[wrong].current?.focus(); return; }
    const address = email.trim();
    const learner = name.trim();

    if (password && !AUTH_API) {
      /* the static preview: nothing is sent; the passwords are dropped */
      setSecret('');
      setConfirm('');
      setTried(false);
      setProblem(null);
      setPreview(true);
      return;
    }
    if (password && !check.token) { setCheckFlag(true); return; }

    inFlight.current = true;
    setBusy(true);
    setProblem(null);
    const r = password
      ? await passwordApi.register({ name: learner, email: address, password: secret, acceptTerms: true, turnstileToken: check.token })
      : await sendCode(address);
    inFlight.current = false;
    setBusy(false);
    setCheckFlag(false);
    if (password) check.reset();
    if (!r.ok) {
      if (r.problem.kind === 'invalid') { setRefused(true); refs.email.current?.focus(); return; }
      showProblem(r.problem);
      return;
    }
    const now = Date.now();
    challenge.set({
      id: r.data.challengeId, email: address, mode: 'register', name: learner, password, sentAt: now,
      expiresAt: now + r.data.expiresIn * 1000, tries: 0, next,
      preview: (r as { preview?: boolean }).preview,
    });
    navigate('/verify-email');
  };

  const continueWithGoogle = async () => {
    if (!terms) { setTried(true); setTermsFor('google'); refs.terms.current?.focus(); return; }
    if (!check.token) { setCheckFlag(true); return; }
    setGoogleBusy(true);
    setProblem(null);
    const r = await authApi.googleStart({ intent: 'register', acceptTerms: true, turnstileToken: check.token });
    check.reset();
    if (r.ok) { window.location.assign(r.data); return; }
    setGoogleBusy(false);
    showProblem(r.problem);
  };

  const explore = () => {
    const learner = name.trim();
    if (learner) progress.saveProfile({ name: learner, handle: learner.toLowerCase().replace(/[^a-z0-9]+/g, '') });
    if (!session.enterPreview({ email: email.trim(), name: learner })) return;
    welcome.arm();
    navigate(next, { replace: true });
  };

  const said = problem ? describeProblem(problem, t, lang) : null;

  return (
    <>
      <h1 className="auth-head">{password ? x.signUp.head : t.register.head}</h1>
      <p className="auth-lead">{password ? x.signUp.lead : t.register.lead}</p>

      <form className="auth-fields" noValidate onSubmit={submit} aria-busy={busy || undefined}>
        {googleSaid ? <AuthAlert tone={googleSaid.tone}>{googleSaid.text}</AuthAlert> : null}
        {said ? <AuthAlert ref={alertRef} detail={said.detail}>{said.text}</AuthAlert> : null}
        {preview ? (
          <AuthAlert tone="info" actions={<Button variant="ghost" size="sm" onClick={explore}>{x.preview.go}</Button>}>
            {x.preview.signUp}
          </AuthAlert>
        ) : null}

        <div className="field">
          <label className="label" htmlFor="name">{t.register.name}</label>
          <input
            ref={refs.name}
            className="input"
            id="name"
            name="name"
            type="text"
            autoComplete="name"
            autoCapitalize="words"
            required
            maxLength={80}
            value={name}
            aria-invalid={showName || undefined}
            aria-describedby="name-note"
            onChange={e => setName(e.target.value)}
            onBlur={() => setLeft(l => ({ ...l, name: true }))}
          />
          <FieldNote id="name-note" hint={t.register.nameHint} error={t.register.badName} showError={showName} />
        </div>

        <div className="field">
          <label className="label" htmlFor="email">{t.email}</label>
          <input
            ref={refs.email}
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
            aria-invalid={showEmail || undefined}
            aria-describedby="email-note"
            onChange={e => { setEmail(e.target.value); setRefused(false); }}
            onBlur={() => setLeft(l => ({ ...l, email: true }))}
          />
          <FieldNote id="email-note" hint={password ? x.signUp.emailHint : t.register.hint} error={t.badEmail} showError={showEmail} />
        </div>

        {password ? (
          <>
            <PasswordField
              id="password"
              label={x.password.label}
              value={secret}
              onChange={v => setSecret(v)}
              onBlur={() => setLeft(l => ({ ...l, password: true }))}
              autoComplete="new-password"
              invalid={showPassword}
              describedBy="password-rules password-note"
              inputRef={refs.password}
              showLabel={x.password.show}
              hideLabel={x.password.hide}
            >
              <PasswordRules id="password-rules" password={secret} email={email} />
              {showPassword ? <FieldNote id="password-note" error={fill(x.password.weak, { n: PASSWORD_MIN })} showError /> : <span id="password-note" hidden />}
            </PasswordField>

            <PasswordField
              id="confirm"
              label={x.password.confirm}
              value={confirm}
              onChange={v => setConfirm(v)}
              onBlur={() => setLeft(l => ({ ...l, confirm: true }))}
              autoComplete="new-password"
              invalid={showConfirm}
              describedBy="confirm-note"
              inputRef={refs.confirm}
              showLabel={x.password.show}
              hideLabel={x.password.hide}
            >
              <FieldNote id="confirm-note" error={confirm === '' ? x.password.confirmEmpty : x.password.mismatch} showError={showConfirm} />
            </PasswordField>
          </>
        ) : null}

        <div className="auth-terms">
          <label className="check" htmlFor="terms">
            <input
              ref={refs.terms}
              id="terms"
              name="terms"
              type="checkbox"
              checked={terms}
              aria-invalid={showTerms || undefined}
              aria-describedby={showTerms ? 'terms-note' : undefined}
              onChange={e => setTerms(e.target.checked)}
            />
            <span>
              {termsBefore}
              <a className="auth-inline" href="/terms" target="_blank" rel="noopener">{termsLink}<span className="sr-only"> {t.register.newTab}</span></a>
              {termsMid}
              <a className="auth-inline" href="/privacy" target="_blank" rel="noopener">{privacyLink}<span className="sr-only"> {t.register.newTab}</span></a>
              {termsAfter}
            </span>
          </label>
          <FieldNote id="terms-note" error={termsFor === 'google' ? t.register.googleTerms : t.register.badTerms} showError={showTerms} />
        </div>

        {needsCheck ? <TurnstileCheck check={check} flagged={checkFlag} /> : null}

        <Button className="auth-submit" type="submit" block loading={busy} aria-disabled={busy || undefined}>
          {password ? x.signUp.submit : t.register.submit}
        </Button>

        <div className="auth-sep">{t.or}</div>

        <GoogleButton
          label={t.google.cta}
          busyLabel={t.google.busy}
          available={google === true}
          busy={googleBusy}
          describedBy={google === false ? 'google-note' : undefined}
          onClick={() => { void continueWithGoogle(); }}
        />
        {google === false ? <p className="auth-note" id="google-note">{t.google.off}</p> : null}
      </form>

      <div className="auth-foot">
        <p>{x.signUp.have} <Link className="auth-link-strong" to={`/login${next !== '/path' ? `?next=${encodeURIComponent(next)}` : ''}`}>{x.signUp.signIn}</Link></p>
      </div>
    </>
  );
}
