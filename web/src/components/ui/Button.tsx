import { Link } from 'react-router-dom';
import type { ButtonHTMLAttributes, ReactNode } from 'react';

export type ButtonVariant = 'primary' | 'ghost' | 'quiet' | 'link';
export type ButtonSize = 'sm' | 'md' | 'lg';

const classes = (variant: ButtonVariant, size: ButtonSize, block?: boolean, extra?: string) =>
  ['btn', `btn-${variant}`, size !== 'md' ? `btn-${size}` : '', block ? 'btn-block' : '', extra ?? '']
    .filter(Boolean).join(' ');

interface CommonProps {
  variant?: ButtonVariant;
  size?: ButtonSize;
  block?: boolean;
  loading?: boolean;
  className?: string;
  children: ReactNode;
}

type ButtonProps = CommonProps & Omit<ButtonHTMLAttributes<HTMLButtonElement>, 'className' | 'children'>;

export function Button({
  variant = 'primary', size = 'md', block, loading, className, children, type = 'button', ...rest
}: ButtonProps) {
  return (
    <button
      type={type}
      className={`${classes(variant, size, block, className)}${loading ? ' is-loading' : ''}`}
      {...rest}
    >
      {children}
    </button>
  );
}

interface LinkButtonProps extends CommonProps {
  to: string;
  /** external links open in a new tab */
  external?: boolean;
  onClick?: () => void;
  /** a fuller name than the visible text, e.g. "Start: Customer churn" */
  'aria-label'?: string;
}

export function LinkButton({
  to, external, variant = 'primary', size = 'md', block, className, children, onClick, 'aria-label': ariaLabel,
}: LinkButtonProps) {
  const cls = classes(variant, size, block, className);
  if (external) {
    return (
      <a className={cls} href={to} target="_blank" rel="noopener noreferrer" onClick={onClick} aria-label={ariaLabel}>
        {children}
      </a>
    );
  }
  return <Link className={cls} to={to} onClick={onClick} aria-label={ariaLabel}>{children}</Link>;
}
