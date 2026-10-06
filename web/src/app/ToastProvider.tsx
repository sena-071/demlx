import { createContext, useCallback, useContext, useMemo, useRef, useState } from 'react';
import type { ReactNode } from 'react';
import { Icon } from '@/components/ui/Icon';
import type { Toast, ToastKind } from '@/types';

interface ToastContextValue {
  toast: (message: string, kind?: ToastKind) => void;
}

const ToastContext = createContext<ToastContextValue | null>(null);

export function ToastProvider({ children }: { children: ReactNode }) {
  const [items, setItems] = useState<Toast[]>([]);
  const nextId = useRef(1);

  const toast = useCallback((message: string, kind: ToastKind = 'ok') => {
    const id = nextId.current++;
    setItems(list => [...list, { id, message, kind }]);
    window.setTimeout(() => {
      setItems(list => list.map(t => (t.id === id ? { ...t, leaving: true } : t)));
      window.setTimeout(() => setItems(list => list.filter(t => t.id !== id)), 300);
    }, 2800);
  }, []);

  const value = useMemo(() => ({ toast }), [toast]);

  return (
    <ToastContext.Provider value={value}>
      {children}
      <div className="toasts" id="toasts" role="status" aria-live="polite">
        {items.map(t => (
          <div key={t.id} className={`toast${t.leaving ? ' out' : ''}`}>
            <Icon name={t.kind === 'info' ? 'info' : 'ok'} />
            <span>{t.message}</span>
          </div>
        ))}
      </div>
    </ToastContext.Provider>
  );
}

export function useToast(): (message: string, kind?: ToastKind) => void {
  const ctx = useContext(ToastContext);
  if (!ctx) throw new Error('useToast must be used inside ToastProvider');
  return ctx.toast;
}
