import { useState } from 'react';
import { Link, useNavigate, useSearchParams } from 'react-router-dom';
import { Button } from '@/components/ui/Button';
import { Field, FormAlert, PasswordField } from '@/components/ui/Field';
import { Icon } from '@/components/ui/Icon';
import { useToast } from '@/app/ToastProvider';
import { usePageTitle } from '@/hooks/usePageTitle';
import { isEmail } from '@/lib/format';
import { session } from '@/services/session';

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
      session.signIn({ email: email.trim() });
      toast('Signed in for this preview');
      navigate(safeNext(params.get('next')), { replace: true });
    }, 700);
  };

  return (
    <>
      <h1>Welcome back</h1>
      <p className="lead auth-lead">Sign in to continue.</p>

      <form className="mt-l" noValidate onSubmit={submit}>
        <FormAlert show={alert} title="That did not work.">
          Check the email and password and try again.
        </FormAlert>

        <Field
          label="Email"
          icon="mail"
          id="email"
          type="email"
          inputMode="email"
          autoComplete="email"
          required
          value={email}
          showError={errors.email}
          error="Enter a valid email address."
          onChange={e => { setEmail(e.target.value); if (errors.email) setErrors(x => ({ ...x, email: false })); }}
          onBlur={() => { if (email.trim()) setErrors(x => ({ ...x, email: !isEmail(email) })); }}
        />

        <PasswordField
          label="Password"
          id="password"
          autoComplete="current-password"
          required
          minLength={8}
          value={password}
          shown={shown}
          onToggle={() => setShown(v => !v)}
          onChange={value => { setPassword(value); if (errors.password) setErrors(x => ({ ...x, password: false })); }}
          showError={errors.password}
          error="Passwords are at least 8 characters."
          trailing={
            <button
              className="btn btn-link"
              style={{ fontSize: 13 }}
              type="button"
              onClick={() => toast('Password reset arrives with the backend phase', 'info')}
            >
              Forgot password?
            </button>
          }
        />

        <label className="check mt-m">
          <input type="checkbox" defaultChecked />
          <span>Keep me signed in on this device</span>
        </label>

        <Button className="mt-l" type="submit" block loading={busy}>Sign in</Button>

        <div className="auth-sep">or</div>
        <Button
          variant="ghost"
          block
          onClick={() => toast('Google sign-in is wired up in the backend phase', 'info')}
        >
          <Icon name="google" /> Continue with Google
        </Button>

        <p className="small muted mt-l" style={{ textAlign: 'center' }}>
          New here? <Link className="btn btn-link" to="/register">Create an account</Link>
        </p>
      </form>
    </>
  );
}
