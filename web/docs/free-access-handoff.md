# Free access, Mentor limits and certificates: frontend hand-off

For Codex (backend). Written by the frontend on 2026-12-24, with the owner's decision to make
DEMLX completely free for the launch period. It replaces the pricing hand-off of 2026-12-23
(`plans-handoff.md`): **withdraw everything that one proposed**, namely `GET /mentor/allowance`
with `plan` / `included` / `proUntil`, 403 `mentor_allowance_used`, the certificate `design`
field, and any plan, subscription or referral model. Everything under "Proposed" below is a
proposal: nothing here is built on the API yet, and the frontend does not change any existing
contract. Adjust names freely and tell the frontend; the code reads every field defensively
and shows nothing it cannot trust.

## What the frontend does now (no backend needed)

- **No pricing anywhere**: the home page's pricing section, its nav link, plan labels, prices,
  upgrade prompts, referral and checkout interfaces are removed. The FAQ's cost answer and one
  line under the hero's button say that all courses, exercises, quizzes and challenges are
  *currently* free. Nothing promises "forever".
- **Sign-in flow restored**: the public bar's **Sign in** goes to `/login`; the hero's
  **Start learning** goes to `/register` for a visitor, or `/path` for a signed-in learner.
  `/login` links to `/register` and back. No onboarding flow was switched on.
- **Every signed-in learner has the same access** to all content and features; there are no
  plan checks in the interface.
- **Mentor**: one line under its welcome says every learner has the same access, within usage
  limits that apply to everyone equally. The questions left, the "limit reached" notice and the
  "unavailable" notice appear only when the API reports them (below). The interface never counts
  questions itself, and it never says "unlimited".
- **Certificates**: one design for every eligible learner (the former premium sheet), titled
  "Certificate of Participation", with the disclaimer that it is not an accredited qualification
  or a professional certification. PNG, PDF (A4 landscape) and print. The sheet carries the
  certificate ID and a QR code to `/verify/<id>` once the API issues it.
- **`/verify/:id`** (public): calls the existing `GET /api/v1/certificates/:id` and shows
  found / not found / cannot check.

## Mentor: what the frontend already handles from the existing API

Matches `api/src/mentor.ts` on the backend branch as it is (6 a minute and 40 a day per learner,
2000 a day in total, the same for everyone):

- 429 `rate_limited` with `Retry-After` → "Mentor has reached a usage limit for now. The limits
  are the same for every learner…" + "You can ask again in …"; the composer is disabled until
  then. (The 429 does not say which limit was reached, so the wording covers all three.)
- 503 `mentor_unavailable` → "Mentor isn't available right now. Please try again later."; the
  composer is disabled.

The send seam in `web/src/services/mentor.ts` is still a placeholder. When it is switched to the
API it calls `limits.pause(retryAfterSeconds)` and `limits.off()` from
`web/src/services/mentorLimits.ts`.

## Proposed: the questions left (optional)

Read when the build sets `VITE_MENTOR_API=on`. `GET /api/v1/mentor/limits` (signed-in learner):

```json
{
  "remaining": 31,                       // questions left today for this learner, as the server counts them
  "limit": 40,                           // the same number for every learner
  "resetsAt": "2026-12-25T00:00:00Z"     // when the daily count starts again (the quota slot's end)
}
```

- `remaining` and `limit` may both be `null` if the server prefers not to publish counts; the UI
  then shows no count. One without the other is ignored.
- The UI shows "Questions left: 31 of 40". At `remaining: 0` it shows "You've used your Mentor
  questions for now…" with "You can ask again in …" from `resetsAt`, and disables the composer.
- Please add the same object as `limits` in the `POST /mentor` 200 response (and in the 429
  body if convenient); the seam passes it to `limits.report()`.
- No plan, tier or entitlement fields: the limits are the same for everyone. The Groq key stays
  in the Worker.

## Certificates

- No `design` field: there is one design. The QR code encodes `https://<site>/verify/<id>`.
- `GET /certificates/:id` stays as in the contract (`{id,name,track,issued,type:"participation"}`);
  `track` is printed as given; `issued` may be milliseconds or ISO.
- Please return JSON for 404 (the page treats a non-JSON answer as "cannot check").
- Eligibility rules are unchanged and stay on the server.

## Not in the frontend, by design

Registration, accounts, Mentor limits and counting, certificate eligibility and verification.
If prices ever return, that is a new brief.

## Preview build only

With no API, `/mentor?limits=left | used | busy | off` shows each Mentor state for review,
labelled "sample" on screen. A build with `VITE_MENTOR_API=on` ignores the parameter.
