import { useEffect, useRef, useState } from 'react';
import type { Flow } from '@/lib/dataflow';

const WIDE = '(min-width: 1024px)';

/**
 * "Data to Intelligence" (lib/dataflow.ts): the wide composition beside
 * the form, or a quieter background behind the heading on phones. The
 * drawing code loads after the form has painted, so the form is usable
 * first; if it cannot load, the page keeps its soft background glow.
 * It lives in the layout, so moving between sign in and register keeps
 * it running instead of starting it again.
 */
export function AuthVisual({ rtl }: { rtl: boolean }) {
  const ref = useRef<HTMLCanvasElement>(null);
  const flow = useRef<Flow | null>(null);
  const rtlNow = useRef(rtl);
  const [wide, setWide] = useState(() => window.matchMedia(WIDE).matches);

  useEffect(() => {
    const mq = window.matchMedia(WIDE);
    const onChange = () => setWide(mq.matches);
    mq.addEventListener('change', onChange);
    return () => mq.removeEventListener('change', onChange);
  }, []);

  useEffect(() => {
    let gone = false;
    const start = () => {
      import('@/lib/dataflow')
        .then(({ mountFlow }) => {
          if (gone) return;
          flow.current = mountFlow(ref.current, { mode: wide ? 'stage' : 'ambient', mirror: rtlNow.current });
          ref.current?.setAttribute('data-live', '');
        })
        .catch(() => { /* the CSS glow stays; nothing else depends on it */ });
    };
    const idle = typeof window.requestIdleCallback === 'function'
      ? window.requestIdleCallback(start, { timeout: 500 })
      : window.setTimeout(start, 80);
    return () => {
      gone = true;
      if (typeof window.cancelIdleCallback === 'function') window.cancelIdleCallback(idle);
      window.clearTimeout(idle);
      flow.current?.destroy();
      flow.current = null;
      ref.current?.removeAttribute('data-live');
    };
  }, [wide]);

  useEffect(() => {
    rtlNow.current = rtl;
    flow.current?.setMirror(rtl);
  }, [rtl]);

  /* while the learner types, the motion slows to a drift */
  useEffect(() => {
    const typing = (el: EventTarget | null) =>
      el instanceof HTMLElement && el.matches('.auth-form input, .auth-form textarea');
    const onIn = (e: FocusEvent) => { if (typing(e.target)) flow.current?.setCalm(true); };
    const onOut = (e: FocusEvent) => { if (!typing(e.relatedTarget)) flow.current?.setCalm(false); };
    document.addEventListener('focusin', onIn);
    document.addEventListener('focusout', onOut);
    return () => {
      document.removeEventListener('focusin', onIn);
      document.removeEventListener('focusout', onOut);
    };
  }, []);

  return <canvas className="auth-flow" ref={ref} />;
}
