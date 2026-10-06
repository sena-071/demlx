import { useId, useState } from 'react';
import { Icon } from './Icon';

export interface AccordionEntry {
  /** the row itself, always visible */
  q: string;
  /** what opens underneath it */
  a: string;
}

interface AccordionProps {
  items: AccordionEntry[];
  /** index open on first paint; -1 leaves every row closed */
  defaultOpen?: number;
  className?: string;
}

/**
 * One open row at a time. The panel stays in the DOM so it can animate,
 * and goes inert while closed so nothing inside it can be tabbed to.
 */
export function Accordion({ items, defaultOpen = 0, className }: AccordionProps) {
  const base = useId();
  const [open, setOpen] = useState(defaultOpen);

  return (
    <div className={`accordion${className ? ` ${className}` : ''}`}>
      {items.map((item, i) => {
        const isOpen = i === open;
        const head = `${base}-h${i}`;
        const panel = `${base}-p${i}`;

        return (
          <div className={`acc-item${isOpen ? ' open' : ''}`} key={item.q}>
            <h3 className="acc-head">
              <button
                className="acc-btn"
                id={head}
                type="button"
                aria-expanded={isOpen}
                aria-controls={panel}
                onClick={() => setOpen(isOpen ? -1 : i)}
              >
                <span className="acc-q">{item.q}</span>
                <span className="acc-sign" aria-hidden="true"><Icon name="chevron" /></span>
              </button>
            </h3>

            <div
              className="acc-panel"
              id={panel}
              role="region"
              aria-labelledby={head}
              inert={!isOpen}
            >
              <div className="acc-clip">
                <p className="acc-a">{item.a}</p>
              </div>
            </div>
          </div>
        );
      })}
    </div>
  );
}
