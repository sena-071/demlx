# DEMLX API v1 · frontend handoff

[Registration, learning, shared Mentor limits, certificates and administration](access.md) · [TypeScript types](contracts.ts)

On workers.dev, only GET /health and GET /certificates/:uuid are public. All other staging Worker routes require a tester bearer token. See [staging access](operations.md#cloudflare-staging). Use a trusted server-side proxy for staging tests. Keep the tester token out of browser code. Code login, registration and recovery require configured outbound mail. Password login uses the previously verified account.

Use the [domain integration guide](domain.md) for the planned HTTPS apex and API host. Browser staging and Worker share an origin. Use `/api/v1` as the base. All paths below are relative to it. In development, serve the compiled UI from Wrangler or proxy `/api` from the Vite origin while preserving Host and Origin. Each mutation needs the browser's matching Origin and JSON, including `{}` for empty requests. Normal request limit is 32 KiB. Send cookies with same-origin requests. Keep session identifiers out of JS. A 204 has no body.

```ts
async function request<T>(path: string, method = 'GET', body?: unknown) {
  const r = await fetch('/api/v1' + path, {
    method, credentials: 'same-origin',
    ...(body === undefined ? {} : {
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    }),
  })
  if (r.status === 204) return
  const payload = await r.json()
  if (!r.ok) throw Object.assign(new Error(payload.error.code), {
    status: r.status, requestId: payload.error.requestId,
  })
  return payload as T
}
```

Every API error has `{error:{code,requestId}}`. Reject unknown fields. Show a sign-in prompt on 401. Handle 400 for validation, 403 for denied access or a locked assessment, 404 for missing objects, 409 for conflicts, 410 for expired attempts, 413/415 for body restrictions and 429 for throttling. On 5xx show a retry option and the request ID. Avoid blindly retrying writes.

## Contact form and Turnstile

Claude's `web/src/services/contact.ts` at frontend commit `fb6a057bce84fda4d14d3d4258cda0ac09a1a1e7` already targets this route. The protected staging Worker serves this build and the API together. Do not embed the tester bearer token in JavaScript or forward it to the Turnstile frame.

Use `POST /api/v1/contact` with exactly these JSON fields.

| Field | Requirement |
|---|---|
| `name` | 2-80 characters, no control characters or angle brackets |
| `email` | Valid reply address up to 254 characters |
| `message` | 10-2,000 characters of plain text |
| `turnstileToken` | Fresh token from the Managed widget, up to 2,048 characters, action `contact` |

Use `VITE_TURNSTILE_SITE_KEY=0x4AAAAAAG9KjETrOv48YmgZ` and `VITE_CONTACT_FORM=on` for the protected staging build. The site key is public. Keep the secret, recipient and sender in Worker secrets. The worker compares the verified hostname with the staging request hostname or the exact production frontend hostname. Google tokens and extra fields are rejected. Reset the widget after each submission, including network errors. Never automatically replay a message.

A 202 response `{"status":"accepted"}` means the configured sending provider returned a message ID. Confirm inbox receipt separately. For 400, handle `invalid_input`, `turnstile_failed` and `turnstile_expired` (including reuse). Show a wait time from `Retry-After` on 429. Keep the draft and show the request ID for 503 `contact_unavailable`. A fresh token cannot resend a duplicate for 10 minutes. Do not render the submitted text as HTML.

The [public preview](https://frontend.demlx-frontend-preview.pages.dev/#contact) routes this POST over a private service binding. The other allowed path is GET of a single public certificate UUID. Private API paths are rejected. Keep the Pages adapter in the deployment. Empty objects receive 400, other origins receive 403 and a correct challenge without an available mailbox returns 503. Never show a success screen without 202. Public contact delivery still needs a verified domain and destination.

## Session and identity

Use the [Part 02 contract](authentication.md) for Google, password registration, login, recovery, the browser staging URL, linking and session rotation. See [operator setup](google-setup.md) for provider configuration.

The public password routes in that contract, health, provider availability, Google login and registration, Google callback, contact submissions, sign-in requests, verification and single-certificate verification do not require a learner session. All other routes require a verified user. Only the server session authorizes requests. The dedicated Part 02 build uses the session API. A separate static demo cannot grant access.

| Method and path | Input | Response |
|---|---|---|
| GET /health | | 200 `{status:"ok"}` after a database probe |
| POST /auth/request | `{email}` | 202 `{challengeId,expiresIn:600}` for sign-in or registration |
| POST /auth/verify | `{challengeId,code}` for sign-in. Registration requires `name`, `acceptTerms:true`, a fresh `turnstileToken` for action `register` | Session and secure cookie |
| GET /auth/session | | Session or 401 |
| POST /auth/logout | `{}` or `{all:true}` to revoke all sessions | 204 |
| GET /account/export | | Account data, progress, preferences, notices, recent attempts, persistent quiz history, challenge results, private project drafts, activity days, reveals and certificates. Download photo separately |
| DELETE /account | `{confirm:"DELETE"}` within five minutes of verification | 204, otherwise reverify |

Use an eight-digit string for the email code, preserving leading zeros. Five wrong guesses invalidate it. The response shape is `{email,name,role,verified:true,at}`, with milliseconds since epoch for `at`. Session lifetime is seven days. On `registration_required_or_disabled`, the code is consumed. Offer registration with a fresh code or support. Existing accounts keep their original names. Only submit passwords to the documented password routes over HTTPS. Email codes cannot sign into password accounts. Clear all cached private state and Mentor history when switching users.

## Learning library and progress

| Method and path | Result or mutation |
|---|---|
| GET /courses | Course map keyed by ID |
| GET /courses/:id/curriculum | Ordered modules with lesson and quiz IDs |
| GET /sources | Source registry keyed by citation sourceId |
| GET /lessons/:id | Lesson blocks with checks and solutions omitted |
| GET /quizzes | Map of quiz metadata keyed by ID. Use question_count for display |
| GET /assessments | Metadata array including track slug, pct and unlocked |
| GET /profile or /progress | Current Profile matching web/src/types/index.ts |
| PATCH /profile | Any nonempty subset of name (2–80), handle (3–30 letters, digits, underscore or dash), bio (up to 500). Returns Profile |
| PUT /profile/avatar | `{avatar}` using AccountPanel's 256×256 JPEG data URL, up to 96 KiB decoded. Returns `{avatar:"/api/v1/profile/avatar?v=<version>"}`. Use this same-origin URL as returned |
| GET or DELETE /profile/avatar | GET returns the signed-in learner's private JPEG. A replaced or deleted version returns 404. DELETE takes `{}` and returns 204 |
| POST /progress | `{action:"enroll",courseId}` returns `{enrolled:true}`. Use `{action:"complete",lessonId}` or `{action:"undo",lessonId}` for `{completed,xpDelta}` |
| POST /lessons/:lesson/exercises/:id/solution | `{}` returns `{solution}` and permanently marks this exercise revealed for that user |
| POST /lessons/:lesson/exercises/:id/submit | `{code}` up to 16,000 characters, or `{completed:true}` for offline practice. Returns `{correct,xpDelta}` |

Use the block's own ID in the exercise path. Profile keys are `lessonId:exerciseId` or `lessonId:practice:blockId`. Lessons grant 10 XP and undo removes 10. Exercises grant 15 on the first solve if unrevealed. Offline practice grants zero. Verification uses author-supplied fragments and never runs learner code. Enrollments and XP are server-owned. Refetch progress after changes. Streaks use UTC activity days. The daily goal is a display preference.

The Cloudflare build produces sanitized `/data/*.json` for the existing catalog and counts. These files support reading and discovery. Replace local grading and solution reveal with API calls before switching the public site. Keep the pre-existing demo deployment separate. Never import localStorage XP, certificates, session roles or quiz scores into the API.

## Attempts and certificates

For quizzes use `/quizzes/:quizId`. For finals use `/assessments/:track` with `data-engineering` or `machine-learning`. A final opens at rounded 25% track progress. The track comes from the owning course because several older quiz stage labels differ. Finals use 12 questions. Item IDs in the profile retain the `assessment:` prefix.

1. POST to the base path plus `/start` with `{}`. Expect 201 with quiz metadata, `attemptId`, ISO `expires`, and ordered `questions`. Keep this order for rendering and submission. Display the deadline.
2. POST to the same base plus `/submit` with `{attemptId,answers:[0,2,1,...]}`. Use one zero-based choice index per question. The response includes `score,total,pct,passed,xpDelta,best,review`. Each review entry has `correct` and optional `explanation,distractors`. Release feedback after submission. On a closed or changed attempt, refetch progress before starting another.
3. The pass mark is 60%. First submission grants 30 XP regardless of score. Retakes can improve the best score without repeat XP. Quiz submission history survives attempt expiry.
4. See [participation rules and responses](access.md#participation). Both introductory courses need only their required quiz submissions. A course award does not attest to a track. Only the owner can download the PDF. Account deletion removes verification.

## Settings and community

- GET or PATCH `/preferences` with any subset of Preferences. The daily goal is an integer from 1 to 100. Other fields are booleans. Public visibility defaults off.
- GET `/leaderboard` returns the first 100 opted-in learners with `id,username,level,xp,joined,you`. Username is their handle. Remove sample rows.
- GET `/notifications` returns the latest 100 visible notices. POST `/notifications/:id/read` with `{}` or `{dismiss:true}`. POST `/notifications/read-all` with `{}`. Both return 204. Push delivery and newsletters are outside these inbox endpoints.
- POST `/admin/users/:id/status` with `{disabled:boolean}` requires an administrator and a student target. Disabling revokes sessions. The API cannot promote a user.

## Mentor

Check [GET /mentor/limits](access.md#mentor) for the rolling limits and retry state. All students use the same budget rules.

POST `/mentor` with `{text,intent?,lessonId?,history?}`. Use the six existing IDs explain, simplify, debug, hint, practice and progress. Send up to 3,000 characters and at most six previous `{role:"you"|"assistant",text}` entries of up to 1,500 characters each. The response is one `{role:"assistant",text,at,limits}` message, with milliseconds for `at`. Replace the pending bubble in services/mentor.ts. Render plain text, keep retry available on 502/503, and ignore late responses after clearing the thread.

Before sending, tell learners that Groq processes their questions and selected context. Exclude secrets and personal data. The Worker adds limited lesson prose when requested and the XP count only for progress requests. There is no server chat archive. A provider timeout or invalid response returns a generic failure.
