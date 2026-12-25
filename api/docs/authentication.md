# Part 02 authentication for Claude

Use relative paths under `/api/v1` on [the dedicated browser preview](https://backend.demlx-frontend-preview.pages.dev/login). See [audit](auth-audit.md), [activation steps](google-setup.md), [types](contracts.ts) and the [general request helper](contract.md).

## Frontend integration

The isolated build of frontend `fb6a057` enables VITE_AUTH_API. The current Google button stays off until credentials are configured and Claude integrates the following changes.

- Keep the existing `{email}` code request and resend. For a new registration, send a fresh Managed Turnstile response with action `register` when submitting the code. Reset it after each attempt. The handoff omitted this required field.
- Google starts with a same-origin JSON POST. Replace the proposed GET navigation with the example below. Registration needs terms acceptance and a fresh `register` token. An explicit link requires a recent email-code login. Never send a return URL. Enable VITE_GOOGLE_AUTH only after testing the configured provider.
- Recovery uses a dedicated `email_code` Turnstile token and purpose `recover`. Submit the proof like a normal sign-in. Google-only students use [Google recovery](https://accounts.google.com/signin/recovery). Do not offer password reset, collect passwords or reassign an account on the strength of a matching email.
- Use the server session after navigation. Client state and redirect parameters grant no permissions. Clear user-specific state when a session changes. Keep all session credentials, OAuth codes and email codes out of browser storage and logs.

## Requests

Send same-origin credentials and `cache: "no-store"`. Mutations require application/json and the exact matching Origin. No wildcard CORS, cross-site credentials or browser bearer tokens. The API rejects foreign origins. The Google callback is a top-level redirect bound to a short-lived browser cookie and state.

| Method and path | Request | Successful response |
|---|---|---|
| GET /auth/methods | Public | 200 `{email:boolean,google:boolean}` configuration flags. Test actual delivery separately |
| POST /auth/request | Public `{email}` for login, registration or resend. For recovery use `{email,purpose:"recover",turnstileToken}` | 202 `{challengeId,expiresIn:600}` after a provider receipt. A resend replaces previous codes |
| POST /auth/verify | Public `{challengeId,code}` for login and recovery. Add `name,acceptTerms:true,turnstileToken` for registration | 200 Session with a new cookie. Recovery revokes prior sessions |
| POST /auth/google/start | Public `{intent:"login"}` or `{intent:"register",acceptTerms:true,turnstileToken}`. For linking send `{intent:"link"}` after signing in by email within five minutes | 200 `{authorizationUrl}` with a five-minute HttpOnly browser cookie |
| GET /auth/google/callback | Google supplies state and code or error | 303 to `/path` on success. Failures return to `/login?google=cancelled`, `unavailable`, `conflict` or `failed` |
| GET /auth/session | Session | 200 `{email,name,verified:true,role,at}` with sign-in time in epoch milliseconds |
| GET /auth/providers | Session | 200 `{email:boolean,google:boolean}` identifies connected methods |
| POST /auth/rotate | Session, `{}` | 204 with replacement cookie. Keeps original deadline and authentication age |
| POST /auth/logout | Session, `{}` or `{all:true}` | 204 with cookie expiry |
| GET /admin/auth | Administrator | 200 AuthMetrics. Active sessions, provider counts and 24-hour event totals |

Addresses are trimmed, lowercased and validated up to 254 characters. Names use 2–80 characters without controls or angle brackets. Codes are strings of eight digits with a ten-minute expiry and five guesses. An existing email user submitting registration again keeps their original identity, name, role and progress. A new student cannot assign a role. Google-only accounts cannot sign in with a mailbox proof.

## Example

```ts
const pending = await request<EmailChallenge>('/auth/request', 'POST', {email})
if (!pending) throw new Error('Code request unavailable')
const proof = {challengeId: pending.challengeId, code}
const body: Verify = registering
  ? {...proof, name, acceptTerms: true, turnstileToken}
  : proof
await request<Session>('/auth/verify', 'POST', body)

async function startGoogle(input: GoogleStart) {
  const data = await request<{authorizationUrl:string}>('/auth/google/start','POST',input)
  if (!data) throw new Error('Google unavailable')
  const url = new URL(data.authorizationUrl)
  if (url.origin !== 'https://accounts.google.com') throw new Error('Invalid provider')
  location.assign(url.href)
}
```

## Errors and retry policy

Errors have `{error:{code,requestId}}`. Never claim inbox receipt. A 400 includes invalid_input, invalid_json, unsupported_email, turnstile_required, turnstile_failed and turnstile_expired. A 401 invalid_code covers a wrong, expired or spent challenge. A 401 sign_in_required means the user needs to sign in. A 403 can mean invalid_origin, forbidden, reauthenticate, registration_required_or_disabled or google_sign_in_required. Only a valid proof permits mailbox-specific guidance. Codes are spent even on registration_required_or_disabled. Start a new challenge when changing modes. Treat a Google conflict as a prompt to sign in normally and link explicitly. Never merge by address.

A 413 rejects oversized bodies. A 415 rejects unsupported media. Respect Retry-After in seconds on 429 rate_limited. A 503 can mean email_unavailable, verification_unavailable, auth_unavailable or google_unavailable. Keep the draft and display the request ID.

D1 limits include ten sends per IP per ten minutes, three per mailbox per fifteen minutes, 500 globally per hour, 30 verifications per IP per ten minutes, 20 registrations per IP per hour, 20 Google starts and 40 callbacks per IP per ten minutes. Rotation allows ten requests per student per minute. Cloudflare also enforces the shared edge limit.

## Security and staging

The host-only `__Host-demlx` cookie is Secure, HttpOnly and SameSite=Strict with a seven-day absolute lifetime. D1 stores its digest. The separate Google cookie is Secure, HttpOnly and SameSite=Lax for the cross-site return. State is atomically consumed before the code exchange. The Worker checks S256 PKCE, RS256 signatures against Google's JWKS, issuer, audience, authorized party when supplied, expiry, age, nonce, subject and verified email. Only Gmail or hosted Google Workspace identities can self-register through Google. Other addresses need a verified DEMLX account and explicit linking. Subject or email conflicts do not open sessions. No Google credentials are retained per student.

The dedicated Pages alias forwards to the staging Worker over a private service binding. The standalone Worker keeps its tester gate. Direct Worker testing uses a separate secret which must never be sent to Pages or Vite. Other preview addresses do not expose account APIs.

Migration 0008 adds provider identity and nonce/state records, email-code purposes, verification timestamps, session methods and security events. Existing accounts keep their email sign-in and session deadlines. Unknown historical verification times stay null until proof. Events record registrations, issued and revoked sessions, rotation, recovery, links and failures. Account deletion removes the event's user reference. Bounded hourly cleanup removes expired state and events older than 90 days.
