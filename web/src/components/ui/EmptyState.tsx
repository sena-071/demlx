import type { ReactNode } from 'react';
import { Icon } from './Icon';
import type { IconName } from '@/data/icons';

interface EmptyStateProps {
  icon: IconName;
  title: string;
  children?: ReactNode;
  action?: ReactNode;
  className?: string;
  style?: React.CSSProperties;
}

/** The dashed panel shown wherever there is genuinely nothing yet. */
export function EmptyState({ icon, title, children, action, className, style }: EmptyStateProps) {
  return (
    <div className={`empty${className ? ` ${className}` : ''}`} style={style}>
      <span className="glyph"><Icon name={icon} /></span>
      <h3>{title}</h3>
      {children ? <p>{children}</p> : null}
      {action}
    </div>
  );
}
