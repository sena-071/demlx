import { useEffect, useRef, useState } from 'react';
import { useTheme } from '@/app/ThemeProvider';
import type { Sculpture } from '@/lib/three/authSculpture';
import { capableDevice, webglAvailable } from '@/lib/three/support';

/* a desktop with a mouse or trackpad gets the live scene; phones, tablets,
   reduced motion, Save-Data, small devices and browsers without WebGL get
   the still of the same sculpture, rendered in Blender */
const LIVE = '(min-width: 1024px) and (pointer: fine) and (prefers-reduced-motion: no-preference)';

/**
 * "Refinery", the sign-in sculpture: raw data becoming intelligence in
 * four stages, read top to bottom - loose fragments, two glass filters
 * that remove some, a lattice that orders the rest, and a red core that
 * builds a result (lib/three/authSculpture.ts, design/blender/
 * auth_sculpture.py).
 * The still shows from the first paint where it is the picture; on a
 * desktop the live scene loads after the form is usable and fades in, and
 * the still takes over if the scene cannot load or the device is too slow
 * for it. It lives in the layout, so moving between the account pages
 * keeps it running instead of starting again.
 */
export function AuthVisual() {
  const { theme } = useTheme();
  const ref = useRef<HTMLCanvasElement>(null);
  const scene = useRef<Sculpture | null>(null);
  const themeNow = useRef(theme);
  /* the cheap checks decide the first paint; whether WebGL works is asked
     only when the scene is about to load, never on the way to the form */
  const [live, setLive] = useState(() => window.matchMedia(LIVE).matches && capableDevice());
  const [ready, setReady] = useState(false);

  useEffect(() => {
    const mq = window.matchMedia(LIVE);
    const onChange = () => setLive(mq.matches && capableDevice());
    mq.addEventListener('change', onChange);
    return () => mq.removeEventListener('change', onChange);
  }, []);

  useEffect(() => {
    if (!live) return;
    let gone = false;
    const start = () => {
      const canvas = ref.current;
      if (!canvas) return;
      if (!webglAvailable()) { setLive(false); return; }
      import('@/lib/three/authSculpture')
        .then(({ mountSculpture }) => mountSculpture(canvas, {
          url: `${import.meta.env.BASE_URL}models/auth-sculpture.glb`,
          theme: themeNow.current,
          onSlow: () => setLive(false),
        }))
        .then(s => {
          if (gone) { s.destroy(); return; }
          scene.current = s;
          setReady(true);
        })
        .catch(() => { if (!gone) setLive(false); });
    };
    const idle = typeof window.requestIdleCallback === 'function'
      ? window.requestIdleCallback(start, { timeout: 600 })
      : window.setTimeout(start, 120);
    return () => {
      gone = true;
      if (typeof window.cancelIdleCallback === 'function') window.cancelIdleCallback(idle);
      window.clearTimeout(idle);
      scene.current?.destroy();
      scene.current = null;
      setReady(false);
    };
  }, [live]);

  useEffect(() => {
    themeNow.current = theme;
    scene.current?.setTheme(theme);
  }, [theme]);

  /* while the learner types, the motion slows to a drift */
  useEffect(() => {
    const typing = (el: EventTarget | null) =>
      el instanceof HTMLElement && el.matches('.auth-form input, .auth-form textarea');
    const onIn = (e: FocusEvent) => { if (typing(e.target)) scene.current?.setCalm(true); };
    const onOut = (e: FocusEvent) => { if (!typing(e.relatedTarget)) scene.current?.setCalm(false); };
    document.addEventListener('focusin', onIn);
    document.addEventListener('focusout', onOut);
    return () => {
      document.removeEventListener('focusin', onIn);
      document.removeEventListener('focusout', onOut);
    };
  }, []);

  const still = `${import.meta.env.BASE_URL}art/auth-sculpture-${theme === 'light' ? 'light' : 'dark'}.webp`;
  return (
    <>
      {live ? null : <img className="auth-still" src={still} alt="" width={1200} height={1200} decoding="async" />}
      {live ? <canvas className="auth-flow" ref={ref} data-live={ready || undefined} /> : null}
    </>
  );
}
