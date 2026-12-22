/// <reference types="vite/client" />

interface ImportMetaEnv {
  /** Base URL of the future API. Empty means "read the static content". */
  readonly VITE_API_BASE?: string;
  /** "on" once POST /api/v1/contact exists on this origin (services/contact.ts) */
  readonly VITE_CONTACT_FORM?: string;
  /** Cloudflare Turnstile public site key (services/turnstile.ts falls back
      to the owner's public key); the secret key stays on the server */
  readonly VITE_TURNSTILE_SITE_KEY?: string;
  /** the contact address shown on the home page; contact@demlx.dev if unset */
  readonly VITE_CONTACT_EMAIL?: string;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}
