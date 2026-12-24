import { useState } from 'react';
import { CODE_LENGTH } from '@/services/auth';

interface CodeInputProps {
  id: string;
  value: string;
  onChange: (digits: string) => void;
  invalid?: boolean;
  disabled?: boolean;
  describedBy?: string;
  autoFocus?: boolean;
  inputRef?: React.Ref<HTMLInputElement>;
}

/**
 * The eight-digit code: one real input, drawn as eight cells in two
 * groups of four. One input rather than eight keeps paste, the browser's
 * one-time-code autofill and screen readers working as they do anywhere
 * else; anything that is not a digit (the space or dash in "1234 5678")
 * is dropped, and paste is never blocked.
 */
export function CodeInput({ id, value, onChange, invalid, disabled, describedBy, autoFocus, inputRef }: CodeInputProps) {
  const [focused, setFocused] = useState(false);
  const active = Math.min(value.length, CODE_LENGTH - 1);

  return (
    <div
      className="code-field"
      data-focused={focused || undefined}
      data-full={value.length === CODE_LENGTH || undefined}
      data-invalid={invalid || undefined}
    >
      <input
        ref={inputRef}
        className="code-input"
        id={id}
        name="code"
        type="text"
        inputMode="numeric"
        autoComplete="one-time-code"
        pattern="[0-9]*"
        spellCheck={false}
        autoCorrect="off"
        autoCapitalize="off"
        dir="ltr"
        value={value}
        disabled={disabled}
        autoFocus={autoFocus}
        aria-invalid={invalid || undefined}
        aria-describedby={describedBy}
        onChange={e => onChange(e.target.value.replace(/\D/g, '').slice(0, CODE_LENGTH))}
        onFocus={e => { setFocused(true); e.currentTarget.select(); }}
        onBlur={() => setFocused(false)}
      />
      <div className="code-cells" aria-hidden="true" dir="ltr">
        {Array.from({ length: CODE_LENGTH }, (_, i) => (
          <span
            key={i}
            className={`code-cell${i === CODE_LENGTH / 2 ? ' code-cell-gap' : ''}`}
            data-filled={value[i] ? true : undefined}
            data-active={focused && i === active && value.length < CODE_LENGTH ? true : undefined}
          >
            {value[i] ?? ''}
          </span>
        ))}
      </div>
    </div>
  );
}
