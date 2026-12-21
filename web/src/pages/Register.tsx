import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Button } from '@/components/ui/Button';
import { Field, FieldError, FormAlert, PasswordField } from '@/components/ui/Field';
import { Icon } from '@/components/ui/Icon';
import { useToast } from '@/app/ToastProvider';
import { usePageTitle } from '@/hooks/usePageTitle';
import { isEmail, isStrongPassword } from '@/lib/format';
import { progress } from '@/services/progress';
import { session } from '@/services/session';
import { welcome } from '@/services/welcome';

const PASSWORD_RULE =
  'Password must be 8-32 characters with uppercase, lowercase, number, and special character';

/**
 * PHASE NOTE: registration is simulated. The form validates properly and
 * records a local profile so the product can be explored; no account is
 * created anywhere until the backend exists.
 */
export default function Register() {
  usePageTitle('Create account');
  const navigate = useNavigate();
  const toast = useToast();

  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [confirm, setConfirm] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirm, setShowConfirm] = useState(false);
  const [terms, setTerms] = useState(false);
  const [errors, setErrors] = useState<Record<string, boolean>>({});
  const [alert, setAlert] = useState(false);
  const [busy, setBusy] = useState(false);

  const clear = (key: string) => setErrors(x => (x[key] ? { ...x, [key]: false } : x));

  const submit = (e: React.FormEvent) => {
    e.preventDefault();
    const next = {
      name: name.trim().length < 2,
      email: !isEmail(email),
      password: !isStrongPassword(password),
      confirm: confirm !== password,
      terms: !terms,
    };
    setErrors(next);
    if (Object.values(next).some(Boolean)) { setAlert(true); return; }

    setAlert(false);
    setBusy(true);
    window.setTimeout(() => {
      const who = name.trim();
      progress.saveProfile({ name: who, handle: who.toLowerCase().replace(/[^a-z0-9]+/g, '') });
      welcome.arm();
      session.signIn({ email: email.trim(), name: who });
      toast('Account created in this preview');
      navigate('/path', { replace: true });
    }, 700);
  };

  return (
    <>
      <h1>Create Account</h1>
      <p className="lead auth-lead">Begin your journey.</p>

      <form className="mt-l" noValidate onSubmit={submit}>
        <FormAlert show={alert} title="Almost.">Check the highlighted fields.</FormAlert>

        <Field
          label="Username"
          icon="profile"
          id="name"
          type="text"
          autoComplete="username"
          required
          minLength={2}
          value={name}
          showError={errors.name}
          error="At least two characters."
          onChange={e => { setName(e.target.value); clear('name'); }}
          onBlur={() => { if (name.trim()) setErrors(x => ({ ...x, name: name.trim().length < 2 })); }}
        />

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
          onChange={e => { setEmail(e.target.value); clear('email'); }}
          onBlur={() => { if (email.trim()) setErrors(x => ({ ...x, email: !isEmail(email) })); }}
        />

        <PasswordField
          label="Password"
          id="password"
          autoComplete="new-password"
          required
          minLength={8}
          maxLength={32}
          value={password}
          shown={showPassword}
          onToggle={() => setShowPassword(v => !v)}
          onChange={value => { setPassword(value); clear('password'); }}
          showError={errors.password}
          error="Password does not meet the rule below."
        />

        <label className="field">
          <span className="label"><Icon name="key" />Confirm password</span>
          <span className="pw-wrap">
            <input
              className="input"
              id="password2"
              type={showConfirm ? 'text' : 'password'}
              autoComplete="new-password"
              required
              value={confirm}
              aria-invalid={errors.confirm ? true : undefined}
              onChange={e => { setConfirm(e.target.value); clear('confirm'); }}
            />
            <button
              className="pw-eye"
              type="button"
              aria-pressed={showConfirm}
              aria-label={showConfirm ? 'Hide password' : 'Show password'}
              aria-controls="password2"
              onClick={() => setShowConfirm(v => !v)}
            >
              <Icon name="eye" className="on" />
              <Icon name="eyeOff" className="off" />
            </button>
          </span>
          <span className="hint">{PASSWORD_RULE}</span>
          <FieldError show={Boolean(errors.confirm)}>Both passwords must match.</FieldError>
        </label>

        <label className="check mt-m">
          <input
            type="checkbox"
            checked={terms}
            onChange={e => { setTerms(e.target.checked); clear('terms'); }}
          />
          <span>I agree to the terms and the privacy notice.</span>
        </label>
        <FieldError show={Boolean(errors.terms)}>Please accept the terms to continue.</FieldError>

        <Button className="mt-l auth-submit" type="submit" block loading={busy}>
          <span>Create account</span>
          <span className="auth-submit-go" aria-hidden="true"><Icon name="arrow" /></span>
        </Button>

        <p className="small muted mt-l" style={{ textAlign: 'center' }}>
          Already have an account? <Link className="btn btn-link" to="/login">Sign in</Link>
        </p>
      </form>
    </>
  );
}
