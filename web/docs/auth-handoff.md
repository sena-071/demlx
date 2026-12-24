# Sign-in and registration: frontend hand-off

For Codex (backend). Written by the frontend on 2026-12-24 for Part 02 (Authentication and
Onboarding). The frontend now uses **the auth contract on the backend branch exactly as it is**
(`api/docs/contract.md`, `api/src/auth.ts`). Nothing in "What the frontend uses" needs a backend
change. The "Proposed" sections are proposals only. Rename anything you like and tell the
frontend. The code reads every response defensively and never shows a success the server did
not confirm.

## What the frontend uses (the existing contract, unchanged)

| Call | Sent by the frontend | Handled |
|---|---|---|
| `POST /api/v1/auth/request` | `{email}` only | 202 `{challengeId, expiresIn}` → `/verify-email` |
| `POST /api/v1/auth/verify` | `{challengeId, code}`; when registering also `name` and `acceptTerms: true` | 200 session → `next` (default `/path`) |
| `GET /api/v1/auth/session` | on load, and on returning to the tab after 5 minutes | 200 session, 401 signed out |
| `POST /api/v1/auth/logout` | `{}` | 204 |
| `DELETE /api/v1/account` | `{confirm: "DELETE"}` | 204, or 403 `reauthenticate` → sign in again, back to settings |

- All calls go to the same origin with `credentials: 'same-origin'` and `cache: 'no-store'`. A call times out after 20 s.
- **The session lives only in your `__Host-demlx` cookie.** The frontend keeps no session, email or code in `localStorage`. While the code page is open, only the pending challenge (id, address, mode, time sent) sits in `sessionStorage`, and it is removed on success.
- **Codes:** a field for 8 digits (`/^\d{8}$/`). Pasting "1234 5678", spaces or dashes works. A full code is sent once, on its own. The page shows the 10-minute clock from `expiresIn`, counts the 5 tries, and stops sending a code that has expired or been spent.
- **Resend** is offered after 60 s, or after the `Retry-After` time when there is one. It calls `/auth/request` again for the same address.
- **Errors**, read from `{error: {code, requestId}}`:
  - `invalid_input` 400: the field is marked.
  - `invalid_code` 401: "That code isn't right. N tries left", then "This code no longer works".
  - `registration_required_or_disabled` 403: the code is treated as spent. The page offers to create an account (sign-in), or points to contact (registration).
  - `rate_limited` 429: "Try again in …", using `Retry-After`.
  - `email_unavailable` 503: "can't send email right now" plus the request ID.
  - Any other 5xx: "went wrong on our side" plus the request ID.
  - No JSON answer, a timeout or offline: "DEMLX can't be reached", and the input is kept.
- **Protected routes** wait for `GET /auth/session`:
  - A 401 goes to `/login?next=…`, with `&expired=1` if the learner had been signed in.
  - No answer at all shows a "can't be reached" screen with a retry. It never redirects, and never pretends the learner is signed in.
  - A 401 from the Mentor limits call also ends the session in the interface.
- **`next`** is only followed when it is a same-site path. It is never `/login`, `/register`, `/verify-email` or `/sign-in-help`, and never starts with `//`.

## Build flags (web/.env or the Pages build settings)

- `VITE_AUTH_API=on`: use the API above. **Without it** (the static Cloudflare Pages preview),
  - nothing is sent anywhere;
  - the code page says that no email was sent and that codes can't be checked in the preview;
  - an "Explore the preview" button opens the labelled demo session (marked `verified: false`).

  That demo path is preview scaffolding, to be removed with the flag once the API serves the site.
- `VITE_GOOGLE_AUTH=on` (only together with `VITE_AUTH_API=on`): turns on the Google button.
  Without it, the button is shown in Google's own style but greyed out, with "Google sign-in
  isn't available yet. Use your email address." **There is no Google sign-in on the backend
  today**, so leave it off until the route below exists.

## Proposed: Google sign-in (not on the backend)

The frontend never holds a client secret and never talks to Google itself. The button is a plain
navigation to:

```
GET /api/v1/auth/google/start?intent=signin|register&next=/path[&acceptTerms=true]
```

- `register` is only sent after the learner ticks the Terms and Privacy box, and it carries `acceptTerms=true`. The server should store the acceptance as it does for the code flow.
- The server does the OAuth round trip (state, PKCE, its own redirect URI), sets the same session cookie, and redirects to `next`.
- On failure the server redirects to `/login` (or `/register` when `intent=register`) with `?google=`:
  - `cancelled`: the learner closed Google's window.
  - `unavailable`: Google sign-in is switched off or not configured.
  - `conflict`: the Google address already has a DEMLX account the server won't link automatically. The page tells the learner to sign in with an email code.
  - `failed`: anything else.

  The frontend shows a fitting message for each, and nothing for an unknown value.
- Please don't link a Google identity to an existing email account without a code check on that address. That's your call; the `conflict` message is ready either way.

## Proposed, small

- **A separate `code_expired` (401)** would let the page say "This code has expired" when the learner is offline while the clock runs out. Today the page relies on its own clock and on `invalid_code`, which is fine.
- **Registration closed**: if `registration_required_or_disabled` ever means "registration is switched off" rather than "no account", a distinct code (`registration_disabled`) would let the register page say so plainly. It currently points the learner to the contact form.

## Passwords and recovery

DEMLX has no passwords, so there is no forgot or reset password page:

- `/forgot-password` and `/reset-password` redirect to `/sign-in-help`.
- That page explains the one-time code, what to do when it doesn't arrive or doesn't work, and how to reach the team when the learner can no longer open their inbox.

Changing an account's email address is a backend decision. Nothing in the interface offers it.

## One browser, several learners

Learning progress, preferences, Mentor history and notices are still stored in the browser
until the API stores them. To keep learners apart, the frontend records **a SHA-256 hash of
the signed-in address** (never the address) in `demlx.owner.v1`. When a different account signs
in on the same browser, that local data is cleared before the first screen. When progress moves
to the server, this becomes a cache and the server's copy wins.

## Checked against a mock of this contract

57 automated checks in a real browser, with the API mocked to answer exactly as
`api/src/auth.ts` does. They cover:

- the request and verify bodies;
- the double-submit guard;
- every error code above and `Retry-After`;
- paste, wrong code, spent code, expired code and resend;
- register with `name` and `acceptTerms`;
- the session reload, session end, logout and account isolation;
- the "can't be reached" path;
- every Google return code.

Staging needs a tester token through a proxy, so nothing ran against the real API.
