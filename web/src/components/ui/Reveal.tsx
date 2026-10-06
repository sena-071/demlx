import type { ElementType, ReactNode } from 'react';
import { useReveal } from '@/hooks/useReveal';

/** Wraps a block so its children fade up the first time it is seen. */
export function Reveal({ as: Tag = 'div', className, children, style }: {
  as?: ElementType;
  className?: string;
  children: ReactNode;
  style?: React.CSSProperties;
}) {
  const ref = useReveal<HTMLDivElement>();
  return (
    <Tag ref={ref} className={`reveal${className ? ` ${className}` : ''}`} style={style}>
      {children}
    </Tag>
  );
}
