import { useEffect, useRef } from 'react';
import type { ReactNode } from 'react';

export interface TabItem {
  id: string;
  label: string;
  panel: ReactNode;
}

/**
 * Accessible tabs: arrow keys move between them, panels are hidden
 * rather than unmounted so scroll position and form state survive.
 */
export function Tabs({ items, active, onChange, label }: {
  items: TabItem[];
  active: string;
  onChange: (id: string) => void;
  label: string;
}) {
  const listRef = useRef<HTMLDivElement>(null);

  // On narrow screens the tab row scrolls: fade the edge that hides more tabs,
  // and keep the active tab in view (horizontally only, the page never jumps).
  const syncEdges = () => {
    const list = listRef.current;
    if (!list) return;
    const left = list.scrollLeft > 2;
    const right = list.scrollLeft + list.clientWidth < list.scrollWidth - 2;
    list.dataset.more = left && right ? 'both' : left ? 'left' : right ? 'right' : '';
  };

  useEffect(() => {
    const list = listRef.current;
    const node = list?.querySelector<HTMLButtonElement>('[role="tab"][aria-selected="true"]');
    node?.setAttribute('tabindex', '0');
    if (list && node && list.scrollWidth > list.clientWidth) {
      const target = node.offsetLeft - (list.clientWidth - node.offsetWidth) / 2;
      list.scrollTo({ left: Math.max(0, target), behavior: 'smooth' });
    }
    syncEdges();
  }, [active]);

  useEffect(() => {
    window.addEventListener('resize', syncEdges);
    return () => window.removeEventListener('resize', syncEdges);
  }, []);

  const move = (step: number) => {
    const index = items.findIndex(i => i.id === active);
    const next = items[(index + step + items.length) % items.length];
    onChange(next.id);
    window.requestAnimationFrame(() => {
      listRef.current?.querySelector<HTMLButtonElement>(`#tab-${next.id}`)?.focus();
    });
  };

  return (
    <div>
      <div className="tabs" role="tablist" aria-label={label} ref={listRef} onScroll={syncEdges}>
        {items.map(item => (
          <button
            key={item.id}
            id={`tab-${item.id}`}
            role="tab"
            type="button"
            aria-controls={`panel-${item.id}`}
            aria-selected={item.id === active}
            tabIndex={item.id === active ? 0 : -1}
            onClick={() => onChange(item.id)}
            onKeyDown={e => {
              if (e.key === 'ArrowRight') { e.preventDefault(); move(1); }
              if (e.key === 'ArrowLeft') { e.preventDefault(); move(-1); }
            }}
          >
            {item.label}
          </button>
        ))}
      </div>

      <div className="section-tight" style={{ paddingTop: 28 }}>
        {items.map(item => (
          <section
            key={item.id}
            className="tabpanel"
            id={`panel-${item.id}`}
            role="tabpanel"
            aria-labelledby={`tab-${item.id}`}
            hidden={item.id !== active}
          >
            {item.id === active ? item.panel : null}
          </section>
        ))}
      </div>
    </div>
  );
}
