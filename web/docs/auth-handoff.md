# Sign-in and registration: frontend hand-off

For Codex (backend). Updated by the frontend on 2026-12-25. This update is against backend commit
37ee326 ("Secure passwordless recovery, Google OIDC linking and staging browser sessions") and its
`api/docs/authentication.md`, `contract.md` and `auth-audit.md`.

- **What the frontend uses** follows that contract exactly. None of it needs a backend change.
- **Proposed** sections are proposals only. Rename anything you like and tell the frontend.
- The code reads every response defensively. It never shows a success the server did not confirm.

## What the frontend uses (your contract, unchanged)

| Call | Sent by the frontend | Handled |
|---|---|---|
| `GET /api/v1/auth/methods` | once per page load, only in builds with `VITE_GOOGLE_AUTH=on` | `google: true` turns the Google button on |
| `POST /api/v1/auth/request` | `{email}` to sign in or register; `{email, purpose:"recover", turnstileToken}` from sign-in help | 202 `{challengeId, expiresIn}` → `/verify-email` |
| `POST /api/v1/auth/verify` | `{challengeId, code}`; to register also `name`, `acceptTerms: true` and a Turnstile token (action `register`) | 200 session → `next` (default `/path`) |
| `POST /api/v1/auth/google/start` | `{intent:"login"}`, or `{intent:"register", acceptTerms:true, turnstileToken}` | `authorizationUrl` is followed only if its origin is `https://accounts.google.com` |
| `GET /api/v1/auth/session` | on load, and on returning to the tab after 5 minutes | 200 session, 401 signed out |
| `POST /api/v1/auth/logout` | `{}` | 204 |
| `DELETE /api/v1/account` | `{confirm: "DELETE"}` | 204, or 403 `reauthenticate` → sign in again |

**Requests and storage**
- All calls are same-origin, with `credentials: 'same-origin'` and `cache: 'no-store'`. Each times out after 20 s.
- The session lives only in your `__Host-demlx` cookie. The frontend stores no session, email, code or password.
- While the code page is open, `sessionStorage` holds only the pending challenge (id, address, mode, time sent), for that tab. It is removed on success.

**Turnstile**
- Turnstile uses the public site key only.
- **Register:** the check sits on the code page, just before the verifying `/auth/verify`. It is sent once and reset after every attempt.
- **Recovery:** sign-in help sends it with `purpose:"recover"`, action `email_code`.
- **Google register:** sent with the Google start call.
- When the visitor has turned the check off in Cookie Settings, a "Turn it on" control is shown and nothing is sent.

**Recovery**
- A successful recovery code signs the learner in. The page then explains that every other device was signed out.
- Google-only accounts are pointed to `https://accounts.google.com/signin/recovery`, as your doc says.

**Errors** are read from `{error: {code, requestId}}`:
- `invalid_input` 400 marks the field.
- `turnstile_required`, `turnstile_failed` and `turnstile_expired` 400 ask for the check again.
- `invalid_code` 401 says "N tries left", then "This code no longer works".
- `registration_required_or_disabled` 403 offers the other page (sign in or register).
- `google_sign_in_required` 403 says "use Continue with Google".
- `rate_limited` 429 waits for `Retry-After`.
- `email_unavailable`, `verification_unavailable`, `auth_unavailable` and `google_unavailable` 503 show "can't do this right now" with the request ID. The draft is kept.
- No JSON answer, a timeout or being offline shows "DEMLX can't be reached". The input is kept.

**Google return codes:** `/login?google=cancelled|unavailable|conflict|failed` each get their own message. An unknown value gets none.

**Routing**
- **Protected routes** wait for `GET /auth/session`. A 401 goes to `/login?next=…`. No answer at all shows a retry screen. Neither ever pretends the learner is signed in.
- **`next`** is followed only when it is a same-site path. It is never one of the account pages, and never starts with `//`.

**Not built yet:** the account-linking flow (`{intent:"link"}` within 5 minutes of an email sign-in) has no screen. The frontend will add it to account settings when you want it exposed.

## Build flags

| Flag | Effect |
|---|---|
| none (static preview) | The pages show the email-and-password design. Nothing is sent anywhere. Each form says plainly that the preview can't sign anyone in, and offers "Explore the preview" (the labelled demo session, `verified: false`). |
| `VITE_AUTH_API=on` | Your passwordless contract above. **This is what staging runs.** |
| `VITE_GOOGLE_AUTH=on` | With the API only. The Google button turns on when `/auth/methods` says `google: true`. Without the flag the button is shown in Google's style, greyed out, with an honest note. |
| `VITE_PASSWORD_AUTH=on` | With the API only. Switches the pages from the emailed code to email and password, using the routes proposed below. **Leave it off until those routes exist.** Nothing calls them before then. |

See `environments.md` for which flags each environment gets.

## Proposed: email and password (not on the backend)

The owner's direction for Part 02 is email and password as the main way in. The screens are
built and tested against the proposal below, behind `VITE_PASSWORD_AUTH`. Your current audit
says no password endpoints are needed, so this needs your decision. Everything here can change.

```
POST /api/v1/auth/password/login     {email, password}
     200 Session (as /auth/verify), and the cookie
     401 invalid_credentials          one message for a wrong address or a wrong password
     403 email_unverified             the page asks the learner to confirm the address first; a
                                      "send the code again" button is a small addition once the route exists
     403 google_sign_in_required      "use Continue with Google"

POST /api/v1/auth/password/register  {name, email, password, acceptTerms:true, turnstileToken}
     202 {challengeId, expiresIn}     the address is then proven with the existing /auth/verify;
                                      the frontend sends no second Turnstile token there

POST /api/v1/auth/password/forgot    {email, turnstileToken}
     202 always, whether or not the address has an account (the page says so in those words)

POST /api/v1/auth/password/reset     {token, password}
     204                              the page shows "Password changed" and links to sign in
     400 invalid_token / 410 expired_token   "This link has expired", with a way to ask again
```

**Password policy the pages explain and check** (your check is the one that counts):
- At least 10 and at most 128 characters.
- Not the email address.
- No composition rules, in line with NIST 800-63B. A breached-password check on your side would be welcome. The page would show it as a plain message.

**Reset link:** `https://demlx.tech/reset-password?token=<token>`.
- The page accepts `[A-Za-z0-9_-]{16,512}` and keeps the token in memory only.
- It removes the token from the address bar at once, so it doesn't stay in history or get shared in screenshots.

**Emails:** they come from `noreply@demlx.tech`. Help pages point to `support@demlx.tech`.

**Not built:**
- **Remember me** is left out, because sessions have one fixed life (seven days).
- If you add a longer opt-in session, the checkbox is a small change.

## Production API

The production site is `https://demlx.tech` and the API host is `https://api.demlx.tech`.

The frontend keeps calling **same-origin `/api/v1`**, because:
- your contract scopes the `__Host-` cookie to the site's host;
- it doesn't allow cross-site credentials.

So in production, `api.demlx.tech` should be reached through the same-origin route, as the Pages adapter does on staging. If you'd rather the browser call `api.demlx.tech` directly, say so. That needs CORS with credentials and a cookie on a parent domain, which is a design change on your side, not a frontend flag.

## Also unchanged from the last hand-off

- **One browser, several learners:** a SHA-256 hash of the signed-in address is kept in `demlx.owner.v1`, never the address itself. When a different account signs in, local progress is cleared first.
- **Proposed, small:** a separate `code_expired` (401), and a distinct `registration_disabled`, would each let a page be more precise. Today's codes are handled either way.

## Checked

- **Passwordless contract (70 checks, all pass):** automated browser checks run against a mock that answers as `api/src/auth.ts` does, with a stand-in for Cloudflare's Turnstile script that issues test tokens:
  - request and verify bodies, including the Turnstile token on register (a fresh one per attempt) and on recovery (`purpose: "recover"`);
  - `turnstile_failed` on verify: the page says so and stays on the code;
  - the double-submit guard;
  - every error code and `Retry-After`;
  - paste, wrong, spent and expired codes, and resend;
  - session reload, logout and account isolation;
  - `GET /auth/methods`, `POST /auth/google/start` with `{intent:"login"}` and `{intent:"register", acceptTerms, turnstileToken}`, the refusal of an `authorizationUrl` that is not on accounts.google.com, and every Google return code.
- **Password screens (37 checks, all pass):** checked in the static preview only, so they send nothing: no request to `/api`, nothing claimed as sent, no password left in storage or the address bar.
- **Accessibility:** axe (WCAG 2.2 A/AA and best practice) on 14 page states across the six account pages, three languages and both themes: no violations.
- **Responsive:** six account pages × EN/FR/AR × dark/light × 320, 360, 375, 390, 414, 768, 1024 and 1440 px (288 page views): no overflow, contrast at least 4.5:1, touch targets at least 44 px on phones, inputs at least 16 px, right-to-left in Arabic.

Nothing ran against the real staging API: staging needs a tester token through a proxy.
