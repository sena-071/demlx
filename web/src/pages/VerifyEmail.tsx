import { useEffect, useRef, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { AuthAlert } from '@/components/auth/AuthAlert';
import { CodeInput } from '@/components/auth/CodeInput';
import { Button, LinkButton } from '@/components/ui/Button';
import { FieldNote } from '@/components/auth/FieldNote';
import { TurnstileCheck } from '@/components/auth/TurnstileCheck';
import { Icon } from '@/components/ui/Icon';
import { clock, describeProblem, fill, useAuthCopy } from '@/data/auth';
import { useAuthExtra } from '@/data/authExtra';
import { useTurnstile } from '@/hooks/useTurnstile';
import { usePageTitle } from '@/hooks/usePageTitle';
import { useLocale } from '@/hooks/useLocale';
import { AUTH_API, CODE_LENGTH, CODE_TRIES, RESEND_AFTER_MS, challenge, maskEmail, sendCode } from '@/services/auth';
import type { AuthProblem, Challenge } from '@/services/auth';
import { session } from '@/services/session';
import { progress } from '@/services/progress';
import { welcome } from '@/services/welcome';

type CodeIssue = 'incomplete' | 'wrong' | 'expired' | 'locked' | 'preview';
type Outcome = 'no-account' | 'disabled';

/** A clock that ticks once a second while the page is open. */
function useNow(): number {
  const [now, setNow] = useState(() => Date.now());
  useEffect(() => {
    const id = window.setInterval(() => setNow(Date.now()), 1000);
    return () => window.clearInterval(id);
  }, []);
  return now;
}

/**
 * The code check, after sign in or register. Only the server's answer
 * moves the learner on: a wrong, expired or spent code is said plainly,
 * a new code can be sent after a short wait (or the server's Retry-After),
 * and five wrong tries end a code as they do on the server. In the static
 * preview, where no code was sent, the page says so and offers the
 * preview instead of checking anything.
 */
export default function VerifyEmail() {
  const t = useAuthCopy();
  const x = useAuthExtra();
  const lang = useLocale();
  usePageTitle(t.verify.title);
  const navigate = useNavigate();
  const now = useNow();

  const [pending, setPending] = useState<Challenge | null>(() => challenge.get());
  const [code, setCode] = useState('');
  const [issue, setIssue] = useState<CodeIssue | null>(null);
  const [outcome, setOutcome] = useState<Outcome | null>(pending?.spent ? (pending.mode === 'signin' ? 'no-account' : 'disabled') : null);
  const [problem, setProblem] = useState<AuthProblem | null>(null);
  const [busy, setBusy] = useState(false);
  const [sending, setSending] = useState(false);
  const [resent, setResent] = useState(false);
  const [holdUntil, setHoldUntil] = useState(0);
  const [done, setDone] = useState(false);
  const inFlight = useRef(false);
  const codeRef = useRef<HTMLInputElement>(null);
  const alertRef = useRef<HTMLDivElement>(null);
  const doneRef = useRef<HTMLHeadingElement>(null);

  useEffect(() => { if (done) doneRef.current?.focus(); }, [done]);
  /* registering by code: the server wants a fresh Turnstile token (action
     "register") with the code, spent by every attempt */
  const needsCheck = Boolean(AUTH_API && pending && pending.mode === 'register' && !pending.password && !pending.preview);
  const check = useTurnstile('register', needsCheck && !done);
  const [checkFlag, setCheckFlag] = useState(false);
  const autoSent = useRef('');
  const sendWhenChecked = useRef<() => void>(() => {});
  useEffect(() => { sendWhenChecked.current(); }, [check.token]);

  if (done) {
    return (
      <div className="auth-done" role="status">
        <span className="auth-done-mark" aria-hidden="true"><Icon name="check" /></span>
        <h1 className="auth-head" ref={doneRef} tabIndex={-1}>{t.verify.done}</h1>
        <p className="auth-lead">{pending?.mode === 'recover' ? x.recover.doneLead : t.verify.doneLead}</p>
      </div>
    );
  }

  if (!pending) {
    return (
      <>
        <h1 className="auth-head">{t.verify.missingHead}</h1>
        <p className="auth-lead">{t.verify.missingLead}</p>
        <div className="auth-fields">
          <LinkButton to="/login" className="auth-submit" block>{t.verify.restart}</LinkButton>
        </div>
      </>
    );
  }

  const c = pending;
  const expired = now >= c.expiresAt;
  const locked = c.tries >= CODE_TRIES;
  const waitUntil = Math.max(c.sentAt + RESEND_AFTER_MS, holdUntil);
  const canResend = !c.preview && now >= waitUntil && !sending;
  const back = c.mode === 'register' ? '/register' : c.mode === 'recover' ? '/sign-in-help' : '/login';
  const masked = maskEmail(c.email);
  const [leadBefore, leadAfter] = (c.preview ? t.verify.leadPreview : t.verify.lead).split('{email}');

  /* what the line under the code says right now */
  const shownIssue: CodeIssue | null = issue ?? (outcome ? null : locked ? 'locked' : expired ? 'expired' : null);
  const issueText = (() => {
    switch (shownIssue) {
      case 'incomplete': return t.verify.incomplete;
      case 'wrong': {
        const left = CODE_TRIES - c.tries;
        return left === 1 ? t.verify.wrongOne : fill(t.verify.wrong, { n: left });
      }
      case 'expired': return t.verify.expired;
      case 'locked': return t.verify.locked;
      case 'preview': return t.verify.previewCheck;
      default: return null;
    }
  })();

  const save = (patch: Partial<Challenge>) => {
    const updated = { ...c, ...patch };
    challenge.set(updated);
    setPending(updated);
    return updated;
  };

  const verify = async (value: string) => {
    if (inFlight.current || outcome) return;
    setResent(false);
    if (value.length < CODE_LENGTH) { setIssue('incomplete'); codeRef.current?.focus(); return; }
    if (c.preview) { setIssue('preview'); return; }
    if (locked) { setIssue('locked'); return; }
    if (Date.now() >= c.expiresAt) { setIssue('expired'); return; }
    if (needsCheck && !check.token) { setCheckFlag(true); return; }

    inFlight.current = true;
    setBusy(true);
    setIssue(null);
    setProblem(null);
    const r = await session.verify(needsCheck
      ? { challengeId: c.id, code: value, name: c.name, acceptTerms: true, turnstileToken: check.token }
      : { challengeId: c.id, code: value });
    inFlight.current = false;
    setBusy(false);
    setCheckFlag(false);
    if (needsCheck) check.reset();

    if (r.ok) {
      challenge.clear();
      welcome.arm();
      setDone(true);
      window.setTimeout(() => navigate(c.next, { replace: true }), 900);
      return;
    }
    switch (r.problem.kind) {
      case 'code': {
        const updated = save({ tries: c.tries + 1 });
        setIssue(Date.now() >= updated.expiresAt ? 'expired' : updated.tries >= CODE_TRIES ? 'locked' : 'wrong');
        codeRef.current?.focus();
        return;
      }
      case 'no-account':
        /* the server spent the code; a fresh one is needed either way */
        save({ spent: true });
        setOutcome(c.mode === 'signin' ? 'no-account' : 'disabled');
        return;
      default:
        setProblem(r.problem);
        window.requestAnimationFrame(() => alertRef.current?.focus());
    }
  };

  const onCode = (digits: string) => {
    const completed = digits.length === CODE_LENGTH && code.length < CODE_LENGTH;
    setCode(digits);
    if (issue === 'incomplete' || issue === 'wrong') setIssue(null);
    /* a full code, typed or pasted, is sent at once (or, when registering,
       as soon as Cloudflare's check has passed: see below) */
    if (completed && !c.preview && !locked && !expired && (!needsCheck || check.token)) {
      autoSent.current = digits;
      void verify(digits);
    }
  };

  /* the code was complete before the check passed: send it once, when the
     token arrives (the effect is above, before the early returns). Never
     twice for the same code: after a refused attempt the check issues a
     new token, and the learner decides what is next. */
  sendWhenChecked.current = () => {
    if (!needsCheck || !check.token || code.length !== CODE_LENGTH || autoSent.current === code) return;
    if (c.preview || locked || expired || outcome) return;
    autoSent.current = code;
    void verify(code);
  };

  const resend = async () => {
    if (!canResend || inFlight.current) return;
    setSending(true);
    setProblem(null);
    setResent(false);
    const r = await sendCode(c.email);
    setSending(false);
    if (!r.ok) {
      if (r.problem.kind === 'rate') setHoldUntil(Date.now() + (r.problem.retryAfter ?? 60) * 1000);
      setProblem(r.problem);
      window.requestAnimationFrame(() => alertRef.current?.focus());
      return;
    }
    const at = Date.now();
    save({ id: r.data.challengeId, sentAt: at, expiresAt: at + r.data.expiresIn * 1000, tries: 0, spent: false });
    setOutcome(null);
    setIssue(null);
    setCode('');
    setResent(true);
    codeRef.current?.focus();
  };

  const explore = () => {
    if (c.mode === 'register' && c.name) {
      progress.saveProfile({ name: c.name, handle: c.name.toLowerCase().replace(/[^a-z0-9]+/g, '') });
    }
    if (!session.enterPreview({ email: c.email, name: c.name })) return;
    challenge.clear();
    welcome.arm();
    navigate(c.next, { replace: true });
  };

  const said = problem ? describeProblem(problem, t, lang) : null;

  return (
    <>
      <h1 className="auth-head">{t.verify.head}</h1>
      <p className="auth-lead">
        {leadBefore}<bdi className="auth-addr" dir="ltr">{masked}</bdi>{leadAfter}
      </p>

      <form className="auth-fields" noValidate aria-busy={busy || undefined} onSubmit={e => { e.preventDefault(); void verify(code); }}>
        {c.preview ? (
          <AuthAlert tone="info" actions={<Button variant="ghost" size="sm" onClick={explore}>{t.verify.previewGo}</Button>}>
            {t.verify.preview}
          </AuthAlert>
        ) : null}
        {outcome === 'no-account' ? (
          <AuthAlert actions={<LinkButton to={`/register?email=${encodeURIComponent(c.email)}`} variant="ghost" size="sm">{t.verify.create}</LinkButton>}>
            {t.verify.noAccount}
          </AuthAlert>
        ) : null}
        {outcome === 'disabled' ? (
          <AuthAlert actions={<LinkButton to="/#contact" variant="ghost" size="sm">{t.verify.contact}</LinkButton>}>
            {t.verify.disabled}
          </AuthAlert>
        ) : null}
        {said ? <AuthAlert ref={alertRef} detail={said.detail}>{said.text}</AuthAlert> : null}
        {resent ? <AuthAlert tone="ok">{t.verify.resent}</AuthAlert> : null}

        <div className="field">
          <label className="label" htmlFor="code">{t.verify.label}</label>
          <CodeInput
            id="code"
            inputRef={codeRef}
            value={code}
            onChange={onCode}
            invalid={Boolean(shownIssue && shownIssue !== 'preview')}
            disabled={Boolean(outcome)}
            describedBy="code-note"
            autoFocus
          />
          <FieldNote
            id="code-note"
            hint={shownIssue === 'preview' ? issueText
              : c.preview || outcome ? null
              : fill(t.verify.expiresIn, { time: clock(c.expiresAt - now) })}
            /* the longest message holds the room when nothing is wrong */
            error={shownIssue && shownIssue !== 'preview' ? issueText : t.verify.locked}
            showError={Boolean(shownIssue && shownIssue !== 'preview')}
          />
        </div>

        {needsCheck ? <TurnstileCheck check={check} flagged={checkFlag} /> : null}

        <Button className="auth-submit" type="submit" block loading={busy} aria-disabled={busy || Boolean(outcome) || undefined}>
          {t.verify.submit}
        </Button>
      </form>

      <div className="auth-foot">
        {c.preview || c.mode === 'recover' ? null : (
          <p className="auth-resend">
            {canResend || sending ? (
              <>
                {t.verify.resendAsk}{' '}
                <button type="button" className="auth-link auth-linkbtn" onClick={resend} aria-disabled={sending || undefined}>
                  {t.verify.resend}
                </button>
              </>
            ) : fill(t.verify.resendIn, { time: clock(waitUntil - now) })}
          </p>
        )}
        <p><Link className="auth-link" to={`${back}?email=${encodeURIComponent(c.email)}`}>{t.verify.change}</Link></p>
      </div>
    </>
  );
}
