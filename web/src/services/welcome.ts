/* ============================================================
   DEMLX — the welcome after sign-in
   Signing in (or registering) arms it; the app layout plays it once on
   the first page it shows (components/layout/WelcomeTransition.tsx).
   Kept in sessionStorage rather than memory so it survives the route
   change and React's development double-mount.
   ============================================================ */
const KEY = 'demlx.welcome';

export const welcome = {
  arm(): void {
    try { window.sessionStorage.setItem(KEY, '1'); } catch { /* storage blocked: no welcome */ }
  },
  pending(): boolean {
    try { return window.sessionStorage.getItem(KEY) === '1'; } catch { return false; }
  },
  clear(): void {
    try { window.sessionStorage.removeItem(KEY); } catch { /* nothing to clear */ }
  },
};
