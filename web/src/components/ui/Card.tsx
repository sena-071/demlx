import type { ReactNode } from 'react';
import { Link } from 'react-router-dom';

interface CardProps {
  padded?: boolean;
  className?: string;
  children: ReactNode;
}

export function Card({ padded = true, className, children }: CardProps) {
  return <div className={`card${padded ? ' card-pad' : ''}${className ? ` ${className}` : ''}`}>{children}</div>;
}

interface CardLinkProps {
  to: string;
  className?: string;
  children: ReactNode;
}

/** A whole card that behaves as one link. */
export function CardLink({ to, className, children }: CardLinkProps) {
  return <Link className={`card card-link${className ? ` ${className}` : ''}`} to={to}>{children}</Link>;
}

/** The hairline header used on list panels. */
export function PanelHead({ title, action, icon }: {
  title: string;
  action?: ReactNode;
  /** a small glyph before the title, when the panel benefits from one */
  icon?: ReactNode;
}) {
  return (
    <div className="panel-head">
      <h3 className={icon ? 'with-glyph' : undefined}>{icon}{title}</h3>
      {action}
    </div>
  );
}
