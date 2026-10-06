import type { InputHTMLAttributes, ReactNode, TextareaHTMLAttributes } from 'react';
import { Icon } from './Icon';
import type { IconName } from '@/data/icons';

/** The inline error line under a field. */
export function FieldError({ show, children }: { show: boolean; children: ReactNode }) {
  return (
    <span className="err" hidden={!show}>
      <Icon name="alert" /><span>{children}</span>
    </span>
  );
}

interface FieldProps extends InputHTMLAttributes<HTMLInputElement> {
  label: ReactNode;
  icon?: IconName;
  error?: string;
  showError?: boolean;
  hint?: ReactNode;
}

export function Field({ label, icon, error, showError, hint, id, ...rest }: FieldProps) {
  return (
    <label className="field">
      <span className="label">{icon ? <Icon name={icon} /> : null}{label}</span>
      <input className="input" id={id} aria-invalid={showError ? true : undefined} {...rest} />
      {hint ? <span className="hint">{hint}</span> : null}
      {error ? <FieldError show={Boolean(showError)}>{error}</FieldError> : null}
    </label>
  );
}

interface TextFieldProps extends TextareaHTMLAttributes<HTMLTextAreaElement> {
  label: ReactNode;
  error?: string;
  showError?: boolean;
  hint?: ReactNode;
  textareaClass?: string;
}

export function TextArea({ label, error, showError, hint, textareaClass, ...rest }: TextFieldProps) {
  return (
    <label className="field">
      <span className="label">{label}</span>
      <textarea
        className={`textarea${textareaClass ? ` ${textareaClass}` : ''}`}
        aria-invalid={showError ? true : undefined}
        {...rest}
      />
      {hint ? <span className="hint">{hint}</span> : null}
      {error ? <FieldError show={Boolean(showError)}>{error}</FieldError> : null}
    </label>
  );
}

/** Password input with the reveal control. */
export function PasswordField({ label, value, onChange, shown, onToggle, id, autoComplete, required, minLength, maxLength, error, showError, hint, trailing }: {
  label: ReactNode;
  value: string;
  onChange: (value: string) => void;
  shown: boolean;
  onToggle: () => void;
  id: string;
  autoComplete?: string;
  required?: boolean;
  minLength?: number;
  maxLength?: number;
  error?: string;
  showError?: boolean;
  hint?: ReactNode;
  trailing?: ReactNode;
}) {
  return (
    <label className="field">
      {trailing ? (
        <span className="row-between" style={{ marginBottom: 8 }}>
          <span className="label" style={{ margin: 0 }}><Icon name="key" />{label}</span>
          {trailing}
        </span>
      ) : (
        <span className="label"><Icon name="key" />{label}</span>
      )}
      <span className="pw-wrap">
        <input
          className="input"
          id={id}
          type={shown ? 'text' : 'password'}
          value={value}
          autoComplete={autoComplete}
          required={required}
          minLength={minLength}
          maxLength={maxLength}
          aria-invalid={showError ? true : undefined}
          onChange={e => onChange(e.target.value)}
        />
        <button
          className="pw-eye"
          type="button"
          aria-pressed={shown}
          aria-label={shown ? 'Hide password' : 'Show password'}
          aria-controls={id}
          onClick={onToggle}
        >
          <Icon name="eye" className="on" />
          <Icon name="eyeOff" className="off" />
        </button>
      </span>
      {hint ? <span className="hint">{hint}</span> : null}
      {error ? <FieldError show={Boolean(showError)}>{error}</FieldError> : null}
    </label>
  );
}

/** The red-bordered alert above a form. */
export function FormAlert({ show, title, children }: { show: boolean; title: string; children: ReactNode }) {
  return (
    <div className="alert" hidden={!show}>
      <Icon name="alert" />
      <div><b>{title}</b> <span>{children}</span></div>
    </div>
  );
}
