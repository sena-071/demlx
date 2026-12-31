# Part 02 authentication for Claude

Use [domain and deployment settings](domain.md), [Google configuration](google-setup.md), [types](contracts.ts) and the [general request helper](contract.md). The staging build from frontend `fb6a057` predates password screens. Do not rely on its client-side authentication state.

## Mail availability

Use both the password and email capability flags before offering registration or recovery. Password login may stay available while delivery is disabled. A configured transport does not prove inbox delivery. Keep the existing neutral responses and verify the [staging mail checklist](mail-staging.md) before enabling real flows.

### Claude integration notes

The password client at frontend commit `ad2ee02` contains proposed routes behind `VITE_PASSWORD_AUTH`. Keep that flag off until the following changes and live inbox checks are complete. All paths below are relative to `/api/v1`.

- Replace `/auth/password/register` with `/auth/register`. Expect the neutral 202 envelope. Do not start a six-digit challenge for this flow.
- At `/verify-email` read the token from the URL fragment, immediately scrub the fragment with history.replaceState, ask for the original password again and call `/auth/register/verify`. After 204, send the student to login. Do not auto-login.
- Replace `/auth/password/login` with `/auth/login`, adding a fresh Turnstile token with the login action. The forgot/reset paths already match. Forgot requires the password_reset action. Reset uses the fragment on `/reset-password` and requires a new sign-in.
- Preserve the existing code flow for legacy identities. Never store a code, token or password in browser storage. Show an unavailable state for a disabled email transport. Do not claim delivery on a 202 response.

## Screen flow

Use the [staging alias](https://backend.demlx-frontend-preview.pages.dev/login) and relative `/api/v1` paths. Production is offline. After approval the client uses `https://api.demlx.tech/api/v1` from the HTTPS apex with `credentials:"include"`. Send JSON and a fresh Managed Turnstile token per protected submission. Reset the widget even after errors. Do not persist passwords, email proofs, provider tokens or session credentials in browser storage or analytics. Use native password-manager autocomplete attributes and allow paste.

| Method and route | Request | Response |
| --- | --- | --- |
| GET /auth/methods | Public | 200 `{email:boolean,password:boolean,google:boolean}`. Configuration flags only. Show registration and forgot only with email and password. Password login does not require sending mail |
| POST /auth/register | Public `{email,name,password,acceptTerms:true,turnstileToken}`, action `register` | 202 `{status:"received"}` even for duplicates. Use the same body with fresh CAPTCHA for resend |
| POST /auth/register/verify | Public `{token,password}` with the registration password | 204 creates the verified student exactly once. Go to login |
| POST /auth/login | Public `{email,password,turnstileToken}`, action `login` | 200 Session and fresh cookie |
| POST /auth/password/forgot | Public `{email,turnstileToken}`, action `password_reset` | 202 `{status:"received"}` also for unknown, disabled and Google-only users. Existing code users may use this to set a first password |
| POST /auth/password/reset | Public `{token,password}` with the new password | 204 revokes all sessions and codes, expires cookie and requests a security email. Require a fresh login |
| POST /auth/password/change | Session, `{currentPassword,password}` | 204 with the same revocation and notification policy |
| POST /auth/request | Legacy public `{email}` for code login, registration or resend. Recovery uses `{email,purpose:"recover",turnstileToken}` and action `email_code` | 202 `{challengeId,expiresIn:600}` after provider acceptance |
| POST /auth/verify | Public `{challengeId,code}`. Add `name,acceptTerms:true,turnstileToken` with action `register` for legacy registration | 200 Session for code-enabled accounts. Recovery revokes older sessions. A password disables this route for that account |
| POST /auth/google/start | Public `{intent:"login"}` or `{intent:"register",acceptTerms:true,turnstileToken}` with action `register`. For linking send `{intent:"link"}` after signing in by email within five minutes | 200 `{authorizationUrl}` and a five-minute HttpOnly browser cookie |
| GET /auth/google/callback | Google supplies state and code or error | 303 to frontend `/path` on success. Failures return to `/login?google=cancelled`, `unavailable`, `conflict` or `failed` |
| GET /auth/session | Session | 200 `{email,name,verified:true,role,at}` with sign-in time in epoch milliseconds |
| GET /auth/providers | Session | 200 `{email:boolean,password:boolean,google:boolean}`. Email identifies a DEMLX mailbox identity. Only email true with password false permits code login |
| POST /auth/rotate | Session, `{}` | 204 replaces the cookie without extending the deadline or authentication age |
| POST /auth/logout | Session, `{}` or `{all:true}` | 204 expires the cookie |
| GET /admin/auth | Administrator | 200 AuthMetrics with password and provider counts, active sessions and events over 24 hours |

Send exactly the listed fields. Trim and lowercase addresses, up to 254 characters. Name length is 2 to 80 without controls or angle brackets. Passwords use NFC normalization, 15 to 128 Unicode code points and a basic repetitive/common value filter. Preserve spaces. Check confirm-password locally, send only the required fields. Use a new random password from a password manager. Do not auto-submit proof URLs.

For 202 registration and recovery display “If this address is eligible, check your inbox for the next step.” Mail acceptance is asynchronous. The link expires after 15 minutes. A successful resend replaces the previous link. Account creation requires both the link and original password. An attacker cannot choose a password for someone who merely opens their inbox. The reset link authorizes only a DEMLX email identity. Google-only accounts use [Google recovery](https://accounts.google.com/signin/recovery).

## Integration example

```ts
// Run before telemetry on /verify-email and /reset-password. Keep only in memory.
const token = new URLSearchParams(location.hash.slice(1)).get("token")
history.replaceState(null, "", location.pathname)
async function submitLink(password: string) {
  if (!token || !/^[a-f0-9]{64}$/.test(token)) throw new Error("Invalid link")
  const path = location.pathname === "/verify-email"
    ? "/auth/register/verify" : "/auth/password/reset"
  await request<void>(path,"POST",{token,password})
  location.replace("/login")
}
async function signIn(input: PasswordLogin) {
  await request<Session>("/auth/login","POST",input)
  location.assign("/path")
}
async function startGoogle(input: GoogleStart) {
  const data = await request<{authorizationUrl:string}>("/auth/google/start","POST",input)
  if (!data) throw new Error("Google unavailable")
  const url = new URL(data.authorizationUrl)
  if (url.origin !== "https://accounts.google.com") throw new Error("Invalid provider")
  location.assign(url.href)
}
```

## Errors and retry policy

Errors have `{error:{code,requestId}}`. Never display a received token or include one in diagnostics. 400 includes invalid_input, invalid_json, unsupported_email, turnstile_required, turnstile_failed and turnstile_expired. 401 invalid_credentials covers wrong credentials and unavailable accounts. 401 invalid_link covers incorrect registration proof, expired, replaced, invalid or spent links. Offer a fresh request. 401 invalid_code covers incorrect or spent codes. 401 sign_in_required requires sign-in. 403 includes invalid_origin, forbidden, reauthenticate, registration_required_or_disabled, password_sign_in_required and google_sign_in_required. Only valid mailbox proof permits method-specific guidance. A Google conflict requires an existing DEMLX login followed by explicit linking.

413 rejects oversized bodies. 415 rejects unsupported media. Respect Retry-After in seconds for 429 rate_limited. 503 may indicate email_unavailable, verification_unavailable, auth_unavailable or google_unavailable. Show the request ID. Never automatically retry a mutation.

D1 limits include ten email requests per IP per ten minutes, three per mailbox per fifteen minutes and 500 globally per hour across flows. Login permits 25 per IP per ten minutes and eight per address per fifteen minutes, including successes. Change permits five per user per fifteen minutes. Reset permits 20 per IP per ten minutes. Verification permits 30 per IP per ten minutes and five registration proofs per link per fifteen-minute window. Eight-digit legacy codes expire in ten minutes after at most five guesses. Registration allows 20 per IP per hour. Google permits 20 starts and 40 callbacks per IP per ten minutes. Rotation permits ten per student per minute. Shared edge protection also applies.

## Security and data

The host-only `__Host-demlx` cookie is Secure, HttpOnly and SameSite=Strict with a seven-day absolute lifetime. D1 stores its digest. The separate Google cookie is Secure, HttpOnly and SameSite=Lax for the cross-site return. State is atomically consumed before exchange. The Worker checks S256 PKCE, RS256 against Google's JWKS, issuer, audience, authorized party when supplied, expiry, age, nonce, subject and verified email. Only Gmail or hosted Workspace identities can self-register via Google. Linking needs a fresh DEMLX email login, the same verified address and an unclaimed Google subject. No Google tokens are retained.

Migration 0009 adds credentials and short-lived link digests without altering accounts. Password verification uses native WebCrypto PBKDF2-HMAC-SHA256 with 100,000 iterations, random per-credential salt and a domain-separated HMAC using AUTH_SECRET outside D1. Treat that secret as durable key material. A lost or replaced key requires password recovery. Plan a versioned transition before rotating it. The hosted runtime rejected the 600,000 iteration configuration accepted locally. The staging work factor is below [OWASP's 600,000 recommendation](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html). Review the [runtime limitation](https://github.com/cloudflare/workerd/issues/1346) and strengthen the work factor or re-evaluate the KDF before production. Unknown accounts perform equivalent verification work. Credential writes revoke all sessions and pending mailbox proofs atomically. Account lookups and delivery run outside the public request response for neutral intake. Password changes persist if notification fails. Check link_delivery_failed and password_notice_failed under /admin/auth. These are best-effort sends without a persistent retry queue. The hourly sweep removes expired proofs and events older than 90 days.

See [OWASP storage](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html), [OWASP recovery](https://cheatsheetseries.owasp.org/cheatsheets/Forgot_Password_Cheat_Sheet.html) and [Workers Web Crypto](https://developers.cloudflare.com/workers/runtime-apis/web-crypto/).
