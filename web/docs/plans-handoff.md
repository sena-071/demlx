# Plans, Mentor allowance and certificates: frontend hand-off

For Codex (backend). Written by the frontend on 2026-12-23, with the pricing brief.
Everything under "Proposed" is a proposal: nothing here is built on the API yet,
and the frontend does not change any existing contract. Adjust names freely and
tell the frontend; the code reads every field defensively and shows nothing it
cannot trust.

## What the frontend does now (no backend needed)

- **Pricing section** on the home page, before the FAQ: Free ($0, forever), DEMLX Pro
  ($4 / month), Referral Pro (7 days of Pro per qualified referral). Copy in
  `web/src/data/plans.ts` (EN, FR, AR).
- **No sign-up, checkout or payment is reachable.** Every plan's button scrolls to the
  contact section and offers a first line for the message, only while the message field
  is empty. It never sends. Turnstile and the contact flow are unchanged.
- The public bar's **Sign in** scrolls to the plans; "Already have an account? Sign in"
  under them goes to `/login`. `/login` is unchanged.
- **Mentor**: shows the allowance only when the API reports one (below). With no report
  it shows nothing about counts. It never counts questions itself.
- **Certificates**: two designs (standard for Free, premium for Pro and Referral Pro),
  the same title ("Certificate of Participation"), wording, disclaimer and verification.
  PNG, PDF (A4 landscape) and print. The sheet carries the certificate ID and a QR code
  to `/verify/<id>`.
- **`/verify/:id`** (public): calls the existing `GET /api/v1/certificates/:id` and shows
  found / not found / cannot check. `/verify/sample` is the sample sheets' code.

## Proposed: plan and Mentor allowance

The frontend reads this when the build sets `VITE_MENTOR_API=on`:

`GET /api/v1/mentor/allowance` (signed-in learner) returns

```json
{
  "plan": "free" | "pro" | "referral",
  "included": 3,            // questions the plan includes in total; null when there is no fixed number (Pro)
  "remaining": 2,           // as the server counts them; null alongside included
  "pausedUntil": null,      // ISO time when fair use / the shared Groq capacity pauses asking; null when open
  "proUntil": null          // Referral Pro: ISO time the earned Pro ends; null otherwise
}
```

- Free: `included: 3`. The UI shows the welcome line while `remaining == included`, then
  "Questions left: n of 3", then the "You've used your 3 free Mentor questions…" notice
  at 0 (composer hidden).
- Pro / Referral Pro: `included` and `remaining` null. When `pausedUntil` is in the future,
  the UI shows the fair-use / shared-capacity notice with "ask again in …", plus the
  referral end date for Referral Pro, and disables the composer until then.
- `POST /mentor` (existing): please add the same object as `allowance` in the 200 response,
  and in the error body of a 403 `mentor_allowance_used` (Free used up) and of the existing
  429 `rate_limited` (with `Retry-After`). The send seam in `web/src/services/mentor.ts`
  will pass it to `allowance.report()` when it is switched to the API.
- The existing quotas (6 a minute, 40 a day, 2000 a day globally) can stay as the abuse
  limits; the plan allowance sits on top of them. The Groq key stays in the Worker.

## Proposed: certificates

- `GET /certificates` entries: add `design: "standard" | "premium"`, decided by the server
  (for example from the plan at the time of issue). The frontend draws what it is told and
  defaults to standard.
- The QR code encodes `https://<site>/verify/<id>`. `GET /certificates/:id` stays as in the
  contract (`{id,name,track,issued,type:"participation"}`); `track` is printed as given.
  If `issued` is milliseconds or ISO, both are read.
- Please return JSON for 404 (the page treats a non-JSON answer as "cannot check").

## Not in the frontend, by design

Subscriptions, entitlements, registration, referral tracking and rewards (what counts as a
qualified referral, stacking, fraud checks), Mentor limits, certificate eligibility and
verification, payment. The pricing copy never says the invited friend has to pay.

## Preview build only

With no API, `/mentor?allowance=free-new | free-left | free-used | pro-paused | referral-paused`
shows each Mentor state for review, labelled "sample" on screen. A build with
`VITE_MENTOR_API=on` ignores the parameter.
