import { Link } from 'react-router-dom';
import { BrandMark } from '@/components/ui/BrandMark';

/* The X keeps the original DEMLX treatment: outlined, hollow interior,
   never a solid glyph. It is drawn rather than typed so it survives any
   font stack. */
function WordmarkX() {
  return (
    <svg className="wx" viewBox="0 0 100 120" fill="none" aria-hidden="true" focusable="false">
      <path
        d="M0 0h30l20 34.3L70 0h30L65 60l35 60H70l-20-34.3L30 120H0l35-60z"
        stroke="currentColor"
        strokeWidth="10"
        strokeLinejoin="round"
      />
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
      <span className="wordmark">
        DEML
        <WordmarkX />
        <span className="sr">X</span>
      </span>
    </>
  );

  return (
    <Link className={`brand${className ? ` ${className}` : ''}`} to={to} aria-label="DEMLX">
      {inner}
    </Link>
  );
}
