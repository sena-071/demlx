# Part 02 authentication audit

The following is the historical audit through migration 0008. See [current authentication](authentication.md) and [domain handoff](domain.md) for the superseding password and domain changes.

## Baseline before implementation

Backend commit `2530fdec8c609f44618e1fb1b5be718fcb59b91f` and staging D1 through 0007 were checked before implementing recovery. The live database had zero users, sessions, progress entries and certificates. The three anonymized Mentor usage entries and two historical audit records are unrelated. A private D1 recovery bookmark was recorded.

- Existing login uses an eight-digit email code. D1 stores an HMAC of the challenge ID and code, a ten-minute deadline and a five-guess limit. Registration also verifies Turnstile and accepts a student name and terms. The database constrains email uniqueness and assigns the student role. No password authentication, password hashes, reset tokens or external identities exist. The frontend demo session cannot authorize any API.
- Host-only Secure HttpOnly SameSite=Strict cookies identify seven-day server sessions. D1 stores only SHA-256 digests. Same-origin JSON and an exact Origin check protect mutations. Session middleware checks disabled status and expiry. Logout supports one session or all sessions. Disabling a student revokes sessions.
- Missing protections included delivery-receipt checking for sign-in codes, distinct recovery, explicit rotation, OAuth, linking, authentication event metrics and a stable same-origin staging URL for a browser callback. Direct workers.dev requests use a confidential tester bearer. The original Pages gateway exposes only contact and public certificate verification.
- Wrangler reported AUTH_SECRET, STAGING_TOKEN, TURNSTILE_SECRET_KEY and GROQ_API_KEY. No mail sender, destination or Google client credentials were configured. Workers Free can send only to verified destinations. Existing local tests used a mail double. No prior test establishes receipt in a real mailbox.

## Original recovery decision, superseded by 0009

Preserve passwordless sign-in. Use a fresh, short-lived mailbox proof for recovery and revoke existing sessions. Keep Google-only accounts on Google recovery. Never enable an additional login factor by matching email addresses. No password endpoints or storage are needed. The [current contract](authentication.md) describes the resulting changes.

## Historical staging validation of 0008

Worker version `0838d6f4-0a76-4936-8c78-329fa1da3e00` serves the API through the [backend preview](https://backend.demlx-frontend-preview.pages.dev/login). The frontend archive came from `fb6a057bce84fda4d14d3d4258cda0ac09a1a1e7`. The staging D1 bookmark was refreshed before applying 0008. Sixteen SQL statements completed. Post-test checks found eight migrations, zero foreign-key violations, zero remaining test users, sessions, OAuth states, email proofs or linked identities. No real students were present.

- Local checks passed all 33 tests, generated binding types, TypeScript, staging dry run, the isolated Vite build and asset checks. A populated pre-upgrade fixture retained account settings, sessions, progress, XP, quiz history, project work, audit entries and certificates. Google tests use ephemeral RSA keys and mocked Google endpoints. They exercise real signature and claims validation, expired and wrong tokens, state and nonce mismatch, PKCE, replay races, conflicting identities, repeat sign-in and linking. Email tests use seeded HMAC proofs and failure-only mail transport. They make no delivery claim.
- Live staging HTTP checks used three temporary users with directly provisioned sessions. They tested Pages-to-Worker transport, foreign origin rejection, admin restrictions, provider unavailability, safe callback redirect, rotation, logout, privacy, Turnstile rejection, learning, R2, PDF and Groq regression paths. Fixtures were deleted. Authentication metrics may include those short-lived staging sessions.
- The Google consent round trip, real email verification and real recovery are untested until external configuration and the frontend changes in the [handoff](authentication.md) are complete. No password support or paid service was added.
