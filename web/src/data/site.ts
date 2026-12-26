/* ============================================================
   DEMLX — the official addresses, in one place
   The site lives at demlx.tech and its API at api.demlx.tech. These are
   for what the page shows and for metadata (canonical address, sharing
   cards). Where the browser sends API requests is set per build
   (VITE_API_BASE, VITE_AUTH_API, ...), never from here: a preview keeps
   talking to its own staging API, not to production.
   ============================================================ */

export const SITE_URL = 'https://demlx.tech';
export const API_URL = 'https://api.demlx.tech';

export const EMAIL = {
  /** questions, partnerships, the contact section */
  contact: 'contact@demlx.tech',
  /** help with an account or a course */
  support: 'support@demlx.tech',
  /** the sender of sign-in, verification and reset emails; never answered */
  noreply: 'noreply@demlx.tech',
} as const;

/** The canonical address of a page of the site. */
export const canonical = (path: string) => `${SITE_URL}${path === '/' ? '/' : path.replace(/\/+$/, '')}`;
