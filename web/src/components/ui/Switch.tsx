/** The pill toggle used in settings. Always paired with a visible label. */
export function Switch({ checked, onChange, label, disabled }: {
  checked: boolean;
  onChange: (checked: boolean) => void;
  label: string;
  /** locked on or off by something outside the learner's control */
  disabled?: boolean;
}) {
  return (
    <label className={`switch${disabled ? ' is-locked' : ''}`}>
      <input
        type="checkbox"
        checked={checked}
        disabled={disabled}
        aria-label={label}
        onChange={e => onChange(e.target.checked)}
      />
      <i />
    </label>
  );
}
