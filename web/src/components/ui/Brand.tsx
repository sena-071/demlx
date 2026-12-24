import { Link } from 'react-router-dom';
import { BrandMark } from '@/components/ui/BrandMark';

/* The X keeps the original DEMLX treatment: outlined, hollow interior,
   never a solid glyph. It is drawn rather than typed so it survives any
   font stack. The geometry is exported so the opening transition draws
   exactly this X, never an approximation of it. */
export const X_VIEWBOX = '0 0 100 120';
export const X_PATH = 'M0 0h30l20 34.3L70 0h30L65 60l35 60H70l-20-34.3L30 120H0l35-60z';
export const X_STROKE = 10;
/* the wordmark beside the logo draws the same outline a little finer (7
   units rather than 10): same shape, same red, lighter arms; the footer's
   large wordmark draws its own, filled, as heavy as its letters
   (GiantWordmark.tsx) */
const WORDMARK_X_STROKE = 7;

export function WordmarkX({ className = 'wx' }: { className?: string }) {
  return (
    <svg className={className} viewBox={X_VIEWBOX} fill="none" aria-hidden="true" focusable="false">
      <path d={X_PATH} stroke="currentColor" strokeWidth={WORDMARK_X_STROKE} strokeLinejoin="round" />
    </svg>
  );
}

interface BrandProps {
  /** where the lockup links to; omit for a static mark */
  to?: string;
  className?: string;
}

export function Brand({ to = '/', className }: BrandProps) {
  const inner = (
    <>
      <BrandMark className="mark" />
      {/* the drawn wordmark is hidden from screen readers and the name is
          one word beside it: "DEMLX", not "DEML" and a separate "X", and
          no aria-label, so the name is the text on screen */}
      <span className="wordmark" aria-hidden="true">
        DEML
        <WordmarkX />
      </span>
      <span className="sr">DEMLX</span>
    </>
  );

  return (
    <Link className={`brand${className ? ` ${className}` : ''}`} to={to}>
      {inner}
    </Link>
  );
}
