# DEMLX frontend: environments

The official site is **https://demlx.tech** and its API is **https://api.demlx.tech**
(`src/data/site.ts`). Those addresses are used for what the page shows and
for metadata (canonical URL, sharing cards). Where the browser sends
requests is decided per build, so a preview never talks to production.

| Build | Where | Settings | What it does |
|---|---|---|---|
| Static preview | `frontend.demlx-frontend-preview.pages.dev` | none | Sends no account requests. The sign-in pages show the email and password design; submitting explains that this preview signs no one in, and offers the sample session. |
| Staging | `backend.demlx-frontend-preview.pages.dev` (built by Codex) | `VITE_AUTH_API=on`, `VITE_CONTACT_FORM=on` | Same-origin `/api/v1`, forwarded by the Pages adapter to the staging Worker. Sign-in by emailed code, the backend's current method. |
| Staging, Google tested | as above | add `VITE_GOOGLE_AUTH=on` | The Google button starts the real OAuth flow. Codex: only after testing the configured provider. |
| Password sign-in | as above | add `VITE_PASSWORD_AUTH=on` | The pages post to the password endpoints proposed in `docs/auth-handoff.md`. Only once Codex has published and confirmed them. |
| Production | `https://demlx.tech` | as staging, once verified | The browser keeps calling same-origin `/api/v1` (the session cookie is host-only and the contract allows no cross-site credentials). The Worker can also answer at `api.demlx.tech`; set `VITE_API_BASE` only if Codex moves browser traffic there, which needs CORS with credentials that the current contract rules out. |

Never put a secret in a `VITE_` variable: everything in them ships to every
browser. The Turnstile site key is public by design; its secret is the
server's.
