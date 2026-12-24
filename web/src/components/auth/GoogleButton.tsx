import { GoogleMark } from '@/components/ui/BrandGlyphs';

interface GoogleButtonProps {
  label: string;
  busyLabel: string;
  available: boolean;
  busy?: boolean;
  /** the note that explains an unavailable button */
  describedBy?: string;
  onClick: () => void;
}

/**
 * "Continue with Google", built to Google's sign-in branding guidelines
 * (developers.google.com/identity/branding-guidelines): the standard
 * colour G on its own white tile, the approved text, Google's light or
 * dark colours (fill #FFFFFF, 1px #747775 stroke, #1F1F1F text; dark:
 * #131314, #8E918F, #E3E3E3), Google Sans Medium where the visitor has it,
 * 12px before the G, 10px after it and 12px after the text. Scaled to the
 * height of the other controls, which the guidelines allow.
 *
 * When the server has no Google sign-in, the button stays visible but
 * does nothing, and the note it points to says why (aria-disabled keeps it
 * focusable, so the explanation is reachable by keyboard).
 */
export function GoogleButton({ label, busyLabel, available, busy, describedBy, onClick }: GoogleButtonProps) {
  return (
    <button
      type="button"
      className={`gsi-btn${busy ? ' is-busy' : ''}`}
      aria-disabled={!available || busy ? true : undefined}
      aria-describedby={describedBy}
      onClick={() => { if (available && !busy) onClick(); }}
    >
      <span className="gsi-logo" aria-hidden="true"><GoogleMark /></span>
      <span className="gsi-text">{busy ? busyLabel : label}</span>
    </button>
  );
}
