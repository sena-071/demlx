/// <reference types="vite/client" />

interface ImportMetaEnv {
  /** Base URL of the future API. Empty means "read the static content". */
  readonly VITE_API_BASE?: string;
  /** "on" once POST /api/v1/contact exists on this origin (services/contact.ts) */
  readonly VITE_CONTACT_FORM?: string;
  /** Cloudflare Turnstile public site key (services/turnstile.ts falls back
      to the owner's public key); the secret key stays on the server */
  readonly VITE_TURNSTILE_SITE_KEY?: string;
  /** the contact address shown on the home page; contact@demlx.tech (data/site.ts) if unset */
  readonly VITE_CONTACT_EMAIL?: string;
  /** "on" once /api/v1/auth/* answers on this origin (services/auth.ts):
      real sign-in by emailed code; off, the static preview sends nothing */
  readonly VITE_AUTH_API?: string;
  /** "on" once Google is configured and tested on this origin
      (POST /api/v1/auth/google/start, backend contract) */
  readonly VITE_GOOGLE_AUTH?: string;
  /** "on" once Codex publishes email + password sign-in (proposed in
      docs/auth-handoff.md). Off with VITE_AUTH_API on, the pages keep the
      working sign-in by emailed code */
  readonly VITE_PASSWORD_AUTH?: string;
  /** "on" once GET /api/v1/mentor/limits exists (services/mentorLimits.ts) */
  readonly VITE_MENTOR_API?: string;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}
