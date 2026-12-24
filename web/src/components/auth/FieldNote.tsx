import type { ReactNode } from 'react';
import { Icon } from '@/components/ui/Icon';

/**
 * The line under a field: its hint, or its error, in the same place. Both
 * are always laid out, one over the other, and only one is visible, so the
 * line keeps the height of the longer one and an error never moves the
 * form, whatever the language. The hidden one is hidden from screen
 * readers too; the field points here with aria-describedby.
 */
export function FieldNote({ id, hint, error, showError }: { id: string; hint?: ReactNode; error: ReactNode; showError: boolean }) {
  return (
    <span className="field-note" id={id}>
      {hint ? <span className="hint" data-off={showError || undefined} aria-hidden={showError || undefined}>{hint}</span> : null}
      <span className="err" data-off={!showError || undefined} aria-hidden={!showError || undefined}>
        <Icon name="alert" /><span>{error}</span>
      </span>
    </span>
  );
}
