import { useState } from 'react';
import { Link, useNavigate, useSearchParams } from 'react-router-dom';
import { Button } from '@/components/ui/Button';
import { Field, FormAlert, PasswordField } from '@/components/ui/Field';
import { Icon } from '@/components/ui/Icon';
import { useToast } from '@/app/ToastProvider';
import { usePageTitle } from '@/hooks/usePageTitle';
import { useCopy, useLocale } from '@/hooks/useLocale';
import { isRtl } from '@/services/locale';
import { isEmail } from '@/lib/format';
import { session } from '@/services/session';
import { welcome } from '@/services/welcome';

/** Where to land after signing in: back where they were headed, or Path. */
function safeNext(raw: string | null): string {
  if (!raw) return '/path';
  if (!raw.startsWith('/') || raw.startsWith('//')) return '/path';
  if (raw.startsWith('/login') || raw.startsWith('/register')) return '/path';
  return raw;
}

/**
 * PHASE NOTE: sign-in is simulated. Nothing is verified and no credential
 * is stored; the form only records that someone signed in so the product
 * shell can appear. Real auth arrives with the backend.
 */
export default function SignIn() {
  const t = useCopy().auth;
  const dir = isRtl(useLocale()) ? 'rtl' : 'ltr';
  usePageTitle('Sign in');
  const navigate = useNavigate();
  const [params] = useSearchParams();
  const toast = useToast();

  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [shown, setShown] = useState(false);
  const [errors, setErrors] = useState<{ email?: boolean; password?: boolean }>({});
  const [alert, setAlert] = useState(false);
  const [busy, setBusy] = useState(false);

  const submit = (e: React.FormEvent) => {
    e.preventDefault();
    const next = { email: !isEmail(email), password: password.length < 8 };
    setErrors(next);
    if (next.email || next.password) { setAlert(true); return; }

    setAlert(false);
    setBusy(true);
    window.setTimeout(() => {
      welcome.arm();
      session.signIn({ email: email.trim() });
      toast('Signed in for this preview');
      navigate(safeNext(params.get('next')), { replace: true });
    }, 700);
  };

  return (
    <div dir={dir}>
      <h1>{t.head}</h1>
      <p className="lead auth-lead">{t.lead}</p>

      <form className="mt-l" noValidate onSubmit={submit}>
        <FormAlert show={alert} title={t.badTitle}>{t.badBody}</FormAlert>

        <Field
          label={t.email}
          icon="mail"
          id="email"
          type="email"
          inputMode="email"
          autoComplete="email"
          required
          value={email}
          showError={errors.email}
          error={t.badEmail}
          onChange={e => { setEmail(e.target.value); if (errors.email) setErrors(x => ({ ...x, email: false })); }}
          onBlur={() => { if (email.trim()) setErrors(x => ({ ...x, email: !isEmail(email) })); }}
        />

        <PasswordField
          label={t.password}
          id="password"
          autoComplete="current-password"
          required
          minLength={8}
          value={password}
          shown={shown}
          onToggle={() => setShown(v => !v)}
          onChange={value => { setPassword(value); if (errors.password) setErrors(x => ({ ...x, password: false })); }}
          showError={errors.password}
          error={t.badPassword}
          trailing={
            <button
              className="btn btn-link"
              style={{ fontSize: 13 }}
              type="button"
              onClick={() => toast('Password reset arrives with the backend phase', 'info')}
            >
              {t.forgot}
            </button>
          }
        />

        <label className="check mt-m">
          <input type="checkbox" defaultChecked />
          <span>{t.keep}</span>
        </label>

        <Button className="mt-l auth-submit" type="submit" block loading={busy}>
          <span>{t.submit}</span>
          <span className="auth-submit-go" aria-hidden="true"><Icon name="arrow" /></span>
        </Button>

        <div className="auth-sep">{t.or}</div>
        <Button
          variant="ghost"
          block
          onClick={() => toast('Google sign-in is wired up in the backend phase', 'info')}
        >
          <Icon name="google" /> {t.google}
        </Button>

        <p className="small muted mt-l" style={{ textAlign: 'center' }}>
          {t.newHere} <Link className="btn btn-link" to="/register">{t.create}</Link>
        </p>
      </form>
    </div>
  );
}
