import { useState } from 'react';
import type { ReactNode, Ref } from 'react';
import { Icon } from '@/components/ui/Icon';
import { PASSWORD_MAX } from '@/services/auth';

interface PasswordFieldProps {
  id: string;
  label: string;
  value: string;
  onChange: (value: string) => void;
  onBlur?: () => void;
  /** current-password to sign in; new-password to create or reset one */
  autoComplete: 'current-password' | 'new-password';
  invalid?: boolean;
  describedBy?: string;
  inputRef?: Ref<HTMLInputElement>;
  showLabel: string;
  hideLabel: string;
  /** beside the label, at the reading end: "Forgot password?" */
  aside?: ReactNode;
  /** under the field: the hint or error, then the rules */
  children?: ReactNode;
}

/**
 * A password on a line, like every field on the account pages, with an
 * eye at its end to show or hide what was typed. The eye is a real button
 * (it says what it will do and whether the password is shown) with no box
 * of its own. The value lives only in the page's state, never in storage.
 */
export function PasswordField({
  id, label, value, onChange, onBlur, autoComplete, invalid, describedBy, inputRef,
  showLabel, hideLabel, aside, children,
}: PasswordFieldProps) {
  const [shown, setShown] = useState(false);
  return (
    <div className="field auth-pw">
      <div className="auth-label-row">
        <label className="label" htmlFor={id}>{label}</label>
        {aside}
      </div>
      <div className="auth-pw-box">
        <input
          ref={inputRef}
          className="input"
          id={id}
          name={id}
          type={shown ? 'text' : 'password'}
          dir="ltr"
          autoComplete={autoComplete}
          autoCapitalize="off"
          autoCorrect="off"
          spellCheck={false}
          required
          maxLength={PASSWORD_MAX}
          value={value}
          aria-invalid={invalid || undefined}
          aria-describedby={describedBy}
          onChange={e => onChange(e.target.value)}
          onBlur={onBlur}
        />
        <button
          type="button"
          className="auth-pw-eye"
          aria-controls={id}
          aria-pressed={shown}
          aria-label={shown ? hideLabel : showLabel}
          onClick={() => setShown(s => !s)}
        >
          <Icon name={shown ? 'eyeOff' : 'eye'} />
        </button>
      </div>
      {children}
    </div>
  );
}
