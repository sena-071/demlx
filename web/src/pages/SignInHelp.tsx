import { useRef, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { AuthAlert } from '@/components/auth/AuthAlert';
import { FieldNote } from '@/components/auth/FieldNote';
import { Fill } from '@/components/auth/Fill';
import { TurnstileCheck } from '@/components/auth/TurnstileCheck';
import { Button, LinkButton } from '@/components/ui/Button';
import { describeProblem, useAuthCopy } from '@/data/auth';
import { useAuthExtra } from '@/data/authExtra';
import { EMAIL } from '@/data/site';
import { useLocale } from '@/hooks/useLocale';
import { usePageTitle } from '@/hooks/usePageTitle';
import { useTurnstile } from '@/hooks/useTurnstile';
import { AUTH_METHOD, authApi, challenge, isEmailAddress } from '@/services/auth';
import type { AuthProblem } from '@/services/auth';

/**
 * Help with signing in.
 * password  the three usual problems, and the way to a reset link.
 * code      (the server's sign-in today) the three ways a code goes wrong,
 *           and account recovery: a code requested with Cloudflare's
 *           check (action "email_code", purpose "recover") that signs the
 *           learner in and signs every other device out. Google-only
 *           accounts are sent to Google's own recovery, as the contract asks.
 * Losing the inbox goes to a person: the server has no address change.
 */
export default function SignInHelp() {
  const t = useAuthCopy();
  const x = useAuthExtra();
  usePageTitle(t.help.title);
  const password = AUTH_METHOD === 'password';
  const addresses = { sender: EMAIL.noreply, support: EMAIL.support };

  return (
    <>
      <h1 className="auth-head">{t.help.head}</h1>
      <p className="auth-lead">{password ? x.helpPw.lead : t.help.lead}</p>

      <dl className="auth-help">
        {(password ? x.helpPw.items : t.help.items).map(item => (
          <div key={item.q}>
            <dt>{item.q}</dt>
            <dd><Fill text={item.a} values={addresses} /></dd>
          </div>
        ))}
      </dl>

      {password ? (
        <div className="auth-fields">
          <LinkButton to="/forgot-password" className="auth-submit" block>{x.helpPw.forgotCta}</LinkButton>
        </div>
      ) : <Recover />}

      <div className="auth-foot">
        <p><Link className="auth-link-strong" to="/login">{t.help.back}</Link></p>
        <p><a className="auth-link" href={`mailto:${EMAIL.support}`} dir="ltr">{EMAIL.support}</a></p>
      </div>
    </>
  );
}

/** Account recovery by emailed code (backend contract, purpose "recover"). */
function Recover() {
  const t = useAuthCopy();
  const x = useAuthExtra();
  const lang = useLocale();
  const navigate = useNavigate();
  const check = useTurnstile('email_code');
  const [email, setEmail] = useState('');
  const [tried, setTried] = useState(false);
  const [checkFlag, setCheckFlag] = useState(false);
  const [problem, setProblem] = useState<AuthProblem | null>(null);
  const [busy, setBusy] = useState(false);
  const inFlight = useRef(false);
  const emailRef = useRef<HTMLInputElement>(null);
  const alertRef = useRef<HTMLDivElement>(null);
  const bad = !isEmailAddress(email);

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (inFlight.current) return;
    setTried(true);
    if (bad) { emailRef.current?.focus(); return; }
    if (!check.token) { setCheckFlag(true); return; }
    inFlight.current = true;
    setBusy(true);
    setProblem(null);
    const address = email.trim();
    const r = await authApi.requestCode(address, { turnstileToken: check.token });
    inFlight.current = false;
    setBusy(false);
    setCheckFlag(false);
    check.reset();
    if (!r.ok) {
      setProblem(r.problem);
      window.requestAnimationFrame(() => alertRef.current?.focus());
      return;
    }
    const now = Date.now();
    challenge.set({
      id: r.data.challengeId, email: address, mode: 'recover', sentAt: now,
      expiresAt: now + r.data.expiresIn * 1000, tries: 0, next: '/path',
    });
    navigate('/verify-email');
  };

  const said = problem ? describeProblem(problem, t, lang) : null;
  return (
    <section className="auth-recover" aria-labelledby="recover-head">
      <h2 id="recover-head">{x.recover.head}</h2>
      <p>{x.recover.lead}</p>
      <form className="auth-fields" noValidate onSubmit={submit} aria-busy={busy || undefined}>
        {said ? <AuthAlert ref={alertRef} detail={said.detail}>{said.text}</AuthAlert> : null}
        <div className="field">
          <label className="label" htmlFor="recover-email">{t.email}</label>
          <input
            ref={emailRef}
            className="input"
            id="recover-email"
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
            aria-invalid={(tried && bad) || undefined}
            aria-describedby="recover-note"
            onChange={e => setEmail(e.target.value)}
          />
          <FieldNote id="recover-note" error={t.badEmail} showError={tried && bad} />
        </div>
        <TurnstileCheck check={check} flagged={checkFlag} />
        <Button className="auth-submit" type="submit" block loading={busy} aria-disabled={busy || undefined}>
          {x.recover.submit}
        </Button>
      </form>
      <p className="auth-note is-start">
        {x.recover.google}{' '}
        <a className="auth-link" href="https://accounts.google.com/signin/recovery" target="_blank" rel="noopener noreferrer">{x.recover.googleLink}</a>
      </p>
    </section>
  );
}
