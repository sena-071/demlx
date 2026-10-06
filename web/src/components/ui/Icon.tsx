import { ICONS } from '@/data/icons';
import type { IconName } from '@/data/icons';

/* Lucide's default stroke of 2 goes spindly at the 11-19px the UI mostly
   uses. 2.6 keeps the glyphs legible at those sizes without turning
   heavy where an icon is set large. Filled brand marks ignore it. */
const STROKE = 2.6;

interface IconProps {
  name: IconName;
  /** extra classes, e.g. "arr" for the arrow that slides on hover */
  className?: string;
}

/**
 * Lucide glyph. Always decorative: label the control, not the icon.
 * The SVG takes its size from the font-size it inherits and its colour from
 * currentColor, so a glyph fits whatever context it is dropped into.
 */
export function Icon({ name, className }: IconProps) {
  const Glyph = ICONS[name];
  return (
    <Glyph
      className={`ic${className ? ` ${className}` : ''}`}
      strokeWidth={STROKE}
      aria-hidden="true"
      focusable="false"
    />
  );
}
