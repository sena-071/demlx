import { useEffect, useId, useRef, useState } from 'react';
import type { ReactNode } from 'react';
import { Icon } from '@/components/ui/Icon';

export interface SelectOption<T extends string> {
  value: T;
  label: string;
  /** a quiet second line, e.g. how many things sit under this option */
  note?: string;
}

/**
 * A listbox that looks like the rest of DEMLX rather than like the
 * operating system. Built on a button and a `role="listbox"` panel so the
 * open state, the tick and the scrollbar can be styled, with the keyboard
 * behaviour a native `<select>` would have given for free:
 * arrows and Home/End move, Enter picks, Escape closes, focus comes back
 * to the trigger, and a click anywhere else dismisses it.
 */
export function Select<T extends string>({
  options, value, onChange, label, id, leading, triggerLabel,
}: {
  options: SelectOption<T>[];
  value: T;
  onChange: (value: T) => void;
  /** names the control for screen readers */
  label: string;
  id?: string;
  /** something to sit before the value, e.g. a glyph */
  leading?: ReactNode;
  /** a shorter face for the trigger; the panel still shows full labels */
  triggerLabel?: string;
}) {
  const auto = useId();
  const listId = id ?? `sel-${auto}`;

  const [open, setOpen] = useState(false);
  const [active, setActive] = useState(0);

  const root = useRef<HTMLDivElement>(null);
  const trigger = useRef<HTMLButtonElement>(null);
  const list = useRef<HTMLDivElement>(null);

  const selected = options.findIndex(o => o.value === value);
  const current = options[selected] ?? options[0];

  /* a click outside, or a scroll of the page, puts the panel away */
  useEffect(() => {
    if (!open) return;
    const away = (event: PointerEvent) => {
      if (!root.current?.contains(event.target as Node)) setOpen(false);
    };
    document.addEventListener('pointerdown', away);
    return () => document.removeEventListener('pointerdown', away);
  }, [open]);

  /* the panel takes focus when it opens, so the arrow keys land somewhere */
  useEffect(() => {
    if (open) {
      setActive(selected < 0 ? 0 : selected);
      list.current?.focus();
    }
  }, [open, selected]);

  /* keep the highlighted row in view when arrowing through a long list */
  useEffect(() => {
    if (!open) return;
    list.current?.querySelectorAll('[role="option"]')[active]
      ?.scrollIntoView({ block: 'nearest' });
  }, [open, active]);

  const close = () => {
    setOpen(false);
    trigger.current?.focus();
  };

  const pick = (index: number) => {
    const option = options[index];
    if (option) onChange(option.value);
    close();
  };

  const onKeyDown = (event: React.KeyboardEvent) => {
    switch (event.key) {
      case 'ArrowDown':
        event.preventDefault();
        setActive(i => Math.min(options.length - 1, i + 1));
        break;
      case 'ArrowUp':
        event.preventDefault();
        setActive(i => Math.max(0, i - 1));
        break;
      case 'Home':
        event.preventDefault();
        setActive(0);
        break;
      case 'End':
        event.preventDefault();
        setActive(options.length - 1);
        break;
      case 'Enter':
      case ' ':
        event.preventDefault();
        pick(active);
        break;
      case 'Escape':
      case 'Tab':
        setOpen(false);
        if (event.key === 'Escape') { event.preventDefault(); trigger.current?.focus(); }
        break;
      default:
    }
  };

  return (
    <div className={`sel${open ? ' is-open' : ''}`} ref={root}>
      <button
        type="button"
        className="sel-trigger"
        ref={trigger}
        aria-haspopup="listbox"
        aria-expanded={open}
        aria-controls={listId}
        /* the name carries the visible face too ("Language: English, EN"),
           so a voice command for what is on screen still finds it */
        aria-label={`${label}: ${current?.label ?? ''}${triggerLabel && triggerLabel !== current?.label ? `, ${triggerLabel}` : ''}`}
        onClick={() => setOpen(v => !v)}
        onKeyDown={event => {
          if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
            event.preventDefault();
            setOpen(true);
          }
        }}
      >
        {leading}
        <span className="sel-value">{triggerLabel ?? current?.label}</span>
        <span className="sel-caret"><Icon name="chevron" /></span>
      </button>

      {open ? (
        <div
          className="sel-panel"
          id={listId}
          role="listbox"
          tabIndex={-1}
          aria-label={label}
          aria-activedescendant={`${listId}-${active}`}
          ref={list}
          onKeyDown={onKeyDown}
        >
          {options.map((option, i) => (
            <div
              key={option.value}
              id={`${listId}-${i}`}
              role="option"
              aria-selected={option.value === value}
              className={`sel-option${i === active ? ' is-active' : ''}${option.value === value ? ' is-picked' : ''}`}
              onPointerEnter={() => setActive(i)}
              onClick={() => pick(i)}
            >
              <span className="sel-option-text">
                {option.label}
                {option.note ? <small>{option.note}</small> : null}
              </span>
              {option.value === value ? <Icon name="check" /> : null}
            </div>
          ))}
        </div>
      ) : null}
    </div>
  );
}
