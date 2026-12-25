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
import { GOOGLE_AUTH, challenge, googleStartUrl, isEmailAddress, isLearnerName, safeNext, sendCode } from '@/services/auth';
import type { AuthProblem } from '@/services/auth';

type FieldKey = 'name' | 'email' | 'terms';

/**
 * Create an account: a name, an address and the terms, nothing more (no
 * password, no phone, no payment; DEMLX is free for now). The server
 * emails a code to prove the address, and the account is created when
 * the code is checked on /verify-email, with the name and the acceptance
 * sent alongside it as the contract asks.
 */
export default function Register() {
  const t = useAuthCopy();
  const lang = useLocale();
  usePageTitle(t.register.title);
  const navigate = useNavigate();
  const [params] = useSearchParams();
  const state = useSessionState();
  const next = safeNext(params.get('next'));

  const pending = challenge.get();
  const [name, setName] = useState(() => (pending?.mode === 'register' ? pending.name ?? '' : ''));
  const [email, setEmail] = useState(() => params.get('email') ?? pending?.email ?? '');
  const [terms, setTerms] = useState(false);
  const [left, setLeft] = useState<Partial<Record<FieldKey, boolean>>>({});
  const [tried, setTried] = useState(false);
  const [refused, setRefused] = useState(false);
  const [problem, setProblem] = useState<AuthProblem | null>(null);
  const [busy, setBusy] = useState(false);
  const [googleBusy, setGoogleBusy] = useState(false);
  /* the terms line names what the acceptance is for */
  const [termsFor, setTermsFor] = useState<'form' | 'google'>('form');
  const inFlight = useRef(false);
  const refs = {
    name: useRef<HTMLInputElement>(null),
    email: useRef<HTMLInputElement>(null),
    terms: useRef<HTMLInputElement>(null),
  };
  const alertRef = useRef<HTMLDivElement>(null);

  /* the code page is next: fetch it while the address is being typed, so
     the button does not stall on a download after the server has answered */
  useEffect(() => { void import('@/pages/VerifyEmail'); }, []);

  if (state.status === 'in' && !inFlight.current) return <Navigate to={next} replace />;

  const bad: Record<FieldKey, boolean> = {
    name: !isLearnerName(name),
    email: !isEmailAddress(email),
    terms: !terms,
  };
  const show = (key: FieldKey, filled: boolean) => bad[key] && (tried || (Boolean(left[key]) && filled));
  const showName = show('name', name.trim() !== '');
  const showEmail = refused || show('email', email.trim() !== '');
  const showTerms = tried && bad.terms;
  const google = googleNotice(params.get('google'), t);
  const [termsBefore, termsLink, termsMid, privacyLink, termsAfter] = t.register.terms;

  const firstBad = (): FieldKey | null => (['name', 'email', 'terms'] as FieldKey[]).find(k => bad[k]) ?? null;

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (inFlight.current) return;
    setTried(true);
    setTermsFor('form');
    const wrong = firstBad();
    if (wrong) { refs[wrong].current?.focus(); return; }
    inFlight.current = true;
    setBusy(true);
    setProblem(null);
    const address = email.trim();
    const r = await sendCode(address);
    inFlight.current = false;
    setBusy(false);
    if (!r.ok) {
      if (r.problem.kind === 'invalid') { setRefused(true); refs.email.current?.focus(); return; }
      setProblem(r.problem);
      window.requestAnimationFrame(() => alertRef.current?.focus());
      return;
    }
    const now = Date.now();
    challenge.set({
      id: r.data.challengeId, email: address, mode: 'register', name: name.trim(), sentAt: now,
      expiresAt: now + r.data.expiresIn * 1000, tries: 0, next, preview: r.preview,
    });
    navigate('/verify-email');
  };

  const continueWithGoogle = () => {
    if (!terms) { setTried(true); setTermsFor('google'); refs.terms.current?.focus(); return; }
    setGoogleBusy(true);
    window.location.assign(googleStartUrl('register', next));
  };

  const said = problem ? describeProblem(problem, t, lang) : null;

  return (
    <>
      <h1 className="auth-head">{t.register.head}</h1>
      <p className="auth-lead">{t.register.lead}</p>

      <form className="auth-fields" noValidate onSubmit={submit} aria-busy={busy || undefined}>
        {google ? <AuthAlert tone={google.tone}>{google.text}</AuthAlert> : null}
        {said ? <AuthAlert ref={alertRef} detail={said.detail}>{said.text}</AuthAlert> : null}

        <label className="field" htmlFor="name">
          <span className="label">{t.register.name}</span>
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
            onBlur={() => setLeft(x => ({ ...x, name: true }))}
          />
          <FieldNote id="name-note" hint={t.register.nameHint} error={t.register.badName} showError={showName} />
        </label>

        <label className="field" htmlFor="email">
          <span className="label">{t.email}</span>
          <input
            ref={refs.email}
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
            aria-invalid={showEmail || undefined}
            aria-describedby="email-note"
            onChange={e => { setEmail(e.target.value); setRefused(false); }}
            onBlur={() => setLeft(x => ({ ...x, email: true }))}
          />
          <FieldNote id="email-note" hint={t.register.hint} error={t.badEmail} showError={showEmail} />
        </label>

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

        <Button className="auth-submit" type="submit" block loading={busy} aria-disabled={busy || undefined}>
          <span>{t.register.submit}</span>
          <span className="auth-submit-go" aria-hidden="true"><Icon name="arrow" /></span>
        </Button>

        <div className="auth-sep">{t.or}</div>

        <GoogleButton
          label={t.google.cta}
          busyLabel={t.google.busy}
          available={GOOGLE_AUTH}
          busy={googleBusy}
          describedBy={GOOGLE_AUTH ? undefined : 'google-note'}
          onClick={continueWithGoogle}
        />
        {GOOGLE_AUTH ? null : <p className="auth-note" id="google-note">{t.google.off}</p>}
      </form>

      <div className="auth-foot">
        <p>{t.register.have} <Link className="auth-link-strong" to={`/login${next !== '/path' ? `?next=${encodeURIComponent(next)}` : ''}`}>{t.register.signIn}</Link></p>
      </div>
    </>
  );
}
