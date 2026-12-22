/* ============================================================
   DEMLX — Google reCAPTCHA v2 (the "I'm not a robot" checkbox)
   Google's own widget, loaded from Google only when the form is switched
   on, the visitor has allowed it, and the form is about to be seen. The
   script is requested once per page; the widget is rendered with explicit
   parameters so its theme and language follow the page's.
   ============================================================ */

interface Grecaptcha {
  render(el: HTMLElement, opts: Record<string, unknown>): number;
  reset(id?: number): void;
  getResponse(id?: number): string;
}
declare global {
  interface Window { grecaptcha?: Grecaptcha; __demlxCaptchaReady?: () => void }
}

let loading: Promise<Grecaptcha> | null = null;

export function loadRecaptcha(lang: string): Promise<Grecaptcha> {
  if (window.grecaptcha?.render) return Promise.resolve(window.grecaptcha);
  if (loading) return loading;
  loading = new Promise<Grecaptcha>((resolve, reject) => {
    const fail = () => { loading = null; script.remove(); reject(new Error('recaptcha_load_failed')); };
    const timer = window.setTimeout(fail, 15000);
    window.__demlxCaptchaReady = () => {
      window.clearTimeout(timer);
      if (window.grecaptcha?.render) resolve(window.grecaptcha); else fail();
    };
    const script = document.createElement('script');
    script.src = `https://www.google.com/recaptcha/api.js?onload=__demlxCaptchaReady&render=explicit&hl=${encodeURIComponent(lang)}`;
    script.async = true;
    script.defer = true;
    script.onerror = () => { window.clearTimeout(timer); fail(); };
    document.head.appendChild(script);
  });
  return loading;
}
