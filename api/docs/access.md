# DEMLX v1 integration for Claude

Use `/api/v1` with the [session and error contract](contract.md) and [TypeScript definitions](contracts.ts). See the [staging report](release.md) for rollout status. Times are UTC seconds except ISO strings and fields explicitly in milliseconds.

## Registration and access

The dashboard opens after the server verifies the account. New registrations use an eight-digit email code, terms acceptance and Turnstile with action `register`. Existing email accounts use just the challenge ID and code. See the [Part 02 contract](authentication.md) for Google sign-in, linking and recovery. The verification response sets the secure session cookie. Only health and public verification of a known certificate ID are open on workers.dev. Other staging routes require the tester proxy. The public review alias forwards contact and public certificate verification. The [authentication staging alias](authentication.md) also exposes the same-origin student API.

```ts
const challenge = await request<{challengeId:string,expiresIn:number}>('/auth/request','POST',{email})
if (!challenge) throw new Error('Verification unavailable')
const identity = { challengeId: challenge.challengeId, code }
const body: Verify = registering
  ? { ...identity, name, acceptTerms: true, turnstileToken }
  : identity
await request('/auth/verify', 'POST', body)
const courses = await request<CourseAccess>('/courses/access')
const availability = await request<MentorLimits>('/mentor/limits')
```

Every verified student has the same access to all registered courses, exercises, quizzes, projects, challenges and both tracks. Use the assessment's `unlocked` flag for the 25% progression rule. Do not compute grades, role, eligibility or XP in the browser.

| Authenticated request | Input | Success |
|---|---|---|
| GET /courses/access | None | CourseAccess maps every registry ID to true |
| GET /progress/history | Optional numeric before cursor | Up to 100 `{cursor,item,score,total,submitted}` entries, newest first |
| GET /analytics | None | Activity |
| GET /projects | None | Project array including private saved work |
| PUT /projects/:id | `{submission}` with 1–12,000 characters | 204. Replaces the private draft. No code execution |

## Removed routes

Remove calls to GET `/pricing`, `/me/subscription`, `/me/entitlements`, `/me/referrals` and `/admin/referrals`, PATCH `/admin/plans/:id`, and POST `/admin/users/:id/subscription` and `/admin/referrals/:id/review`. An authenticated request gets 404. Staging access and session checks can reject the request earlier. Registration rejects `planIntent` and `referralCode`. Do not send them or display purchase, expiry or invitation prompts. No compatibility endpoint is needed.

## Mentor

GET `/mentor/limits` returns MentorLimits. Show the per-account rolling 24-hour remaining requests and check `available` before sending. The minute and day budgets include dispatched attempts, including failures. Reservations prevent simultaneous overspending. Rejected requests that never reserve consume no units. Short questions can fit when longer ones cannot. Refresh after each response. The shared budget can run out while the student still has capacity.

POST `/mentor` follows the [base contract](contract.md#mentor). A 400 `mentor_topic` indicates an unrelated request. Shorten excessive context on 413. For 429, respect Retry-After and refetch availability before retrying. Retry timing is in seconds until the next useful check. Worker quota errors return `rate_limited`. On a successful answer, pass `limits` to `limits.report()`. The `resetsAt` ISO time is the next daily slot release in the rolling window, or null when no requests are held. The window has no fixed midnight reset. A busy provider can return 502 or 503. A missing key or disabled model reports `unconfigured`. Never retry in a loop.

## Challenges

GET `/challenges` returns the latest 100 published Challenge entries. An empty list means no events have opened yet. POST `/challenges/:id/submit` accepts `{answer}` with 1–600 characters. The server compares normalized, case-folded text and returns `{correct,xpDelta}`. The first correct answer during the open interval earns 150 XP. Repeat submissions earn zero. The submission limit is 10 per minute per account. GET `/challenges/:id/leaderboard` returns up to 100 `{handle,xp,at}` entries ordered by first correct submission. Visibility follows showOnBoard.

## Participation

| Endpoint | Input | Success |
|---|---|---|
| GET /certificates/eligibility | Student | Eligibility array including the stable scope |
| POST /certificates | Student, `{scope}` from eligibility | Existing or newly issued Certificate |
| GET /certificates | Student | Certificate array, newest first |
| GET /certificates/:id/pdf | Owner | PDF attachment. Fetch as a blob |
| GET /certificates/:id | Public | Verification or 404 |

Python Foundations (`python-foundations`) and Statistics for ML (`statistics-for-ml`) require all associated quiz submissions only. Other courses require all curriculum lessons and quizzes. Tracks require all curriculum items across the track. Automatic issuance is idempotent. For a course use its title as subject and show the track only as context. New awards use the common PARTICIPATION template, version 1. Always download the original PDF to preserve earlier designs. The only title is **Certificate of Participation**. Show the registered name, issue date and ID. Use the exact verificationUrl for the QR code. Never imply accreditation. The Pages adapter supplies the subject title as `track` for the current verification UI. The direct Worker contract retains the registry slug and `subject` separately. The PDF QR links directly to the canonical Worker JSON so a static preview upload cannot break it. Public verification omits design, email, account ID and history. Deleting the account removes verification.

## Administration

All admin routes require a verified administrator session. A student receives 403. Changes to settings, published challenges and student status are audited. The certificate list is read-only. Issuance uses the same server checks for everyone.

| Endpoint | Input | Success |
|---|---|---|
| GET /admin/overview | None | Arrays for users, activity, progress, completions, quizzes, challenges, certificates, usage, capacity, abuse. Mail configuration flags are in mail |
| GET /admin/certificates | Optional numeric before cursor | Up to 100 `{cursor,id,uid,scope,issued}` rows |
| GET /admin/settings | None | AdminPolicy and singleton id |
| PATCH /admin/settings | Nonempty strict partial AdminPolicy | Updated policy and id |
| POST /admin/users/:id/status | `{disabled:boolean}` | 204. Disabling revokes sessions |
| POST /admin/challenges | `{title,prompt,dataset,answer,opens,closes}` | 201 `{id}`. HTTPS dataset, title 3–120, prompt 10–4,000, answer 1–600, closes after opens |
| GET /admin/audit | Optional numeric before cursor | Up to 100 `{seq,actor,action,target,detail,at}` rows. detail is JSON text |

All policy values are integers. user_day 1–20, user_minute 1–4, rpm 1–10, rpd 1–100, tpm 1,000–8,000, tpd 1,000–200,000, input_tpm and output_tpm 500–8,000, concurrent 1–4 and safety_pct 10–90. Restrictive values can pause requests. Use `PATCH /admin/settings` with `{"user_day":8}` to adjust the daily cap. Completion counts require all course curriculum entries. Participation eligibility is tracked separately.

Errors follow `{error:{code,requestId}}`. Handle 400 invalid_input, unsupported_email, turnstile_required, turnstile_failed, turnstile_expired or invalid_window. A 401 needs sign-in. A 403 includes forbidden, not_eligible, locked, invalid_origin or staging_access_required. A 404 includes challenge_not_open. A 503 can indicate unavailable verification, contact or email.
