# DEMLX backend operations

## System boundaries

A single TypeScript Worker serves the Vite build and handles `/api/v1`. Only `api/site` is public. Build it with the allowlist in `scripts/assets.mjs`. The Worker imports the original course data from the same Git revision. Keep authored IDs stable. Update content, run the library tests and rebuild both surfaces together. If questions change while an attempt is open, its version check forces a restart. The existing demo and repository history contain answers. Treat current questions as learning material, never as a confidential examination bank.

D1 transactions coordinate single-use challenges, revocable sessions, quota counters, course and quiz state, opt-in rankings, inbox state and certificate issuance. Database constraints and triggers tie XP to the unique learner/item record. Lookups always bind values. No cache participates in authorization. Static assets handle the immutable bundle. Use private R2 objects for profile photos. The hourly scheduled handler removes expired data in bounded batches, then deletes up to 500 discarded objects. A failed R2 deletion leaves the work available for retry. Extra queues, Durable Objects and KV would add unnecessary coordination at this scale.

## Run locally

Use Node 24 and the locked dependencies. Run `npm run setup` then `npm run build` at the root of the isolated worktree. For backend-only checks on this baseline, run `npm ci` in `api/` with the committed web build. Always rebuild from the intended frontend revision for deployment. The rest of this guide assumes the working directory is `api/`.

1. Run `npm run migrate` for local D1 and `npm run check` for asset filtering, generated types, TypeScript checks, Miniflare integration tests and a staging dry run. No provider account is needed for these tests. The suite substitutes email, edge throttling and outbound Groq calls. D1, R2, routing, quotas and scheduled cleanup use the local runtime.
2. Create an ignored `.dev.vars` containing local-only AUTH_SECRET, MAIL_FROM, CONTACT_TO, TURNSTILE_SECRET_KEY and GROQ_API_KEY values. Generate a fresh high-entropy secret of at least 32 random bytes for each environment. Never use deployment credentials for unit tests. Interactive Mentor requests with a real key contact Groq. Prefer a dedicated test account and synthetic content.
3. Run `npm run dev`. Use the Worker origin for both browser and API requests. Local email uses the [Cloudflare simulator](https://developers.cloudflare.com/email-service/observability/local-development/sending/). Treat local output and any captured mail as sensitive.
4. Check `GET /api/v1/health`, the homepage and a direct visit to /login. See [the contract](contract.md) before enabling account and grading flows. Do not import demo progress or restore client-provided grades.

## Cloudflare staging

See [official domain and mail setup](domain.md) and [revised authentication](authentication.md). Use `node scripts/staging-password.mjs` for isolated password hashing and revocation tests before mail activation. The script requires the existing staging D1 authorization, seeds an expiring synthetic digest, verifies reset, replay, change and session rejection, then removes the temporary user. It stops when mail is configured. After mail configuration use consenting test inboxes and real browser challenges.

For Part 02 read the [audit](auth-audit.md), [browser contract](authentication.md) and [Google and email activation guide](google-setup.md). The backend Pages preview forwards same-origin requests through its service binding. Direct Worker tests still use the separate tester token. Never forward that token to Pages.

The staging Worker uses the [demlx-staging health probe](https://demlx-staging.demlx-api.workers.dev/api/v1/health). The health probe and certificate verification GETs are public. Other direct requests, including the asset binding, requires a tester bearer token in addition to any learner session. A browser without it receives 403. Keep the token in a trusted development proxy or test harness. Never put it in Vite variables, a query string or a client bundle. The production environment has no workers.dev route.

The staging D1 database is pinned by UUID in wrangler.jsonc. Check the target with `npx wrangler whoami` and `npx wrangler d1 migrations list DB --env staging --remote`. From api/, run `npm run check` before a release. Review [migration precautions](release.md#database) and confirm a D1 backup bookmark, then use `npx wrangler d1 migrations apply DB --remote --env staging` for new migrations and `npx wrangler deploy --env staging` to deploy. The required staging secrets are AUTH_SECRET, STAGING_TOKEN, GROQ_API_KEY and TURNSTILE_SECRET_KEY. Contact delivery also needs verified MAIL_FROM and CONTACT_TO settings. Manage them through [Cloudflare Worker secrets](https://developers.cloudflare.com/workers/configuration/secrets/). Do not reuse production secrets.

### Protected contact staging

The backend worktree owns the staging deployment. On Windows run the following from `api/`. The dedicated authentication preview uses Pages branch label `backend` and build flag VITE_AUTH_API=on. Do not override the `frontend` alias for Part 02. The staging build runs **after** the ordinary checks because `npm run check` regenerates the baseline assets.

```powershell
git fetch origin frontend
npm.cmd run check
.\scripts\build-staging.ps1
npm.cmd test
npx.cmd wrangler deploy --env staging
.\scripts\prepare-pages.ps1
Push-Location preview
try {
  ..\node_modules\.bin\wrangler.cmd pages deploy --project-name demlx-frontend-preview --branch backend --commit-hash fb6a057bce84fda4d14d3d4258cda0ac09a1a1e7 --commit-dirty=true
} finally { Pop-Location }
.\scripts\test-staging.ps1
```

Stop if any step fails. The build reads an exact frontend commit using Git archive inside the ignored `.wrangler` directory, checks for content drift and bundles the public widget ID. It never switches branches. The tester gate protects private routes on workers.dev. Use the dedicated Pages alias for browser sessions. Use a trusted staging proxy or isolated tester browser to add authorization exclusively to the exact staging origin. No separate CORS permissions are needed. An unauthenticated browser receives 403. The public review alias uses the staging service binding for the contact POST and public certificate UUID verification. Run `node scripts/test-preview.mjs` after any Pages upload.

The Managed widget **DEMLX contact - staging** is authorized for `demlx-staging.demlx-api.workers.dev` and `demlx-frontend-preview.pages.dev` (including its subdomains). The Worker requires the exact request hostname and the correct action, `contact` for messages or `register` for registration. Keep production on separate credentials. To rotate, use the [Turnstile dashboard](https://developers.cloudflare.com/turnstile/get-started/widget-management/) and `npx.cmd wrangler secret put TURNSTILE_SECRET_KEY --env staging` at a hidden prompt. Do not log tokens or submit them in URLs. [Siteverify](https://developers.cloudflare.com/turnstile/get-started/server-side-validation/) must confirm a fresh challenge before a send.

1. Onboard a domain under Cloudflare Email Sending and confirm its authentication records. Confirm ownership of the DEMLX destination inbox through Cloudflare's verification email. On the free plan, sending is limited to verified destinations. Do not treat a frontend placeholder or a DNS record as proof of mailbox ownership.
2. Run `npx.cmd wrangler secret put MAIL_FROM --env staging` with the approved sender, then `npx.cmd wrangler secret put CONTACT_TO --env staging` with the verified destination. MAIL_FROM is shared with sign-in codes. The submitter is the reply address only. Missing settings and missing provider receipts return 503.
3. Open `/#contact` on the protected staging origin. In a real browser complete the check, submit a unique non-sensitive reference once and verify the same reference in the destination inbox. Record the request ID and timestamp only. Automated smoke tests deliberately submit invalid input and cannot confirm inbox delivery. Recheck OTP delivery separately.
4. If a request times out, check the mailbox before retrying. Contact attempts are limited to 12 per minute per IP. After verification the ceilings are 5 per IP per 10 minutes, 3 per reply address per 15 minutes and 100 per hour overall. D1 atomically reserves a token for 6 minutes and the normalized sender/message pair for 10 minutes, including uncertain sends. Only keyed digests go into the existing quota table. The scheduled sweep removes expired entries. No message body or token is persisted there.

### Complete staging integrations

1. For Mentor, staging already uses a dedicated key. For rotation, issue a separate [Groq API key](https://console.groq.com/keys) with provider-side usage limits. Run `npx wrangler secret put GROQ_API_KEY --env staging` and paste the key at the masked prompt. The Worker uses [GPT-OSS 20B](https://console.groq.com/docs/model/openai/gpt-oss-20b). An absent key yields 503. Provider throttling yields 429. Other upstream failures yield 502.
2. For OTP, use [Cloudflare Email Service](https://developers.cloudflare.com/email-service/get-started/send-emails/) to onboard a sending domain. Verify a test recipient through the emailed link. The [free plan](https://developers.cloudflare.com/email-service/platform/pricing/) supports verified recipients only. Run `npx wrangler secret put MAIL_FROM --env staging` and enter the sender address on that domain. The sender and the recipient are separate. Do not change inbound MX records for outbound-only setup.
3. AVATARS is bound to `demlx-staging-avatars` in staging and `demlx-production-avatars` in production. Both use Standard storage in Western Europe. The local binding uses simulated storage. Keep r2.dev access disabled, with no public custom domains. Check each bucket with `npx wrangler r2 bucket dev-url get BUCKET` and `npx wrangler r2 bucket domain list BUCKET`. No browser-side storage keys or CORS policy are needed. Replaced and deleted objects are removed immediately after the D1 update. The scheduled cleanup retries failed deletions and removes abandoned uploads.

### Repeat live tests

The staging tester token on the provisioning computer is encrypted with Windows DPAPI at `%LOCALAPPDATA%\DEMLX\staging.dpapi` for the Windows user who created it. Under that account run the following from PowerShell in api/.

```powershell
.\scripts\test-staging.ps1
.\scripts\test-staging.ps1 -Email
```

The first command creates three short-lived fixture sessions (two students and an isolated administrator) directly in staging D1, exercises the HTTPS API and removes only the generated users. It uploads a JPEG, checks privacy and replacement, deletes the image and makes one short Groq request. Both services must respond for the suite to pass. These tests do not establish email delivery. The second command sends one code to the test address you enter. Type it only at the masked prompt. It verifies ownership and signs out an existing account without registering a new learner. No real email is sent by the automated local suite.

If the provisioning profile is unavailable, rotate STAGING_TOKEN to a new random 32-byte value encoded as 64 hex characters via Wrangler. Refresh the local Windows file with a secure prompt under the new operator account.

```powershell
$vault = Join-Path $env:LOCALAPPDATA 'DEMLX'
New-Item -ItemType Directory -Force -Path $vault | Out-Null
Read-Host 'New staging token' -AsSecureString | ConvertFrom-SecureString | Set-Content -LiteralPath (Join-Path $vault 'staging.dpapi') -Encoding ASCII -NoNewline
```

## Production rollout

Production requires separate owner approval. Keep Groq on the Free plan. Keep separate D1, R2, signing and provider credentials for production. Test Claude's UI on staging against the documented API with no simulated sign-in or scoring. Review privacy disclosures, data retention, monitor alerts and rollback ownership. Confirm the exact production hostname and bind it to the production Worker only after approval. No push to main or existing hosting change is needed for staging.

## Access, privacy and abuse controls

A sign-in request is throttled by IP, address and global quota. Challenge proofs use HMAC, session tokens are random, and D1 stores only session digests. The browser receives a host-only Secure, HttpOnly, Strict cookie. Mutations require matching Origin and bounded JSON bodies. The per-location edge limiter is supplemented by D1 counters. Tune limits after measuring real traffic, including shared school networks. Disable an abusive student through the admin status endpoint. Grant operator roles only to individually verified accounts through audited, restricted D1 administration. Never expose a self-service role mutation.

The [capacity policy](release.md) controls all Mentor traffic. Never log request bodies, IP addresses, tokens, email codes, prompts or upstream errors. Mentor history stays with the client. Review provider retention terms and learner consent before rollout. The Worker forwards the question, selected context and supplied history. Certificates disclose the recorded learner name when a holder shares the verification URL. Account deletion removes D1 records by cascade and photos through the cleanup handler. Restore procedures must honor previous deletions.

## Monitoring and recovery

- Workers observability records request ID, method, status and execution time. Correlate failures with the response's X-Request-Id and `npx wrangler tail --env staging`. Configure dashboard alerts for 5xx rates, p95 latency, email failures, Mentor 502s, D1 errors, CPU limits, R2 failures and missed cron runs before launch. Investigate growing expired-row counts or a rising discarded_avatars backlog. Check D1 scans, writes and queueing before scaling. Use indexed key lookups and keep the static catalog off D1.
- Before a migration record the UTC deployment time and a [D1 Time Travel](https://developers.cloudflare.com/d1/reference/time-travel/) bookmark using `npx wrangler d1 time-travel info DB --env staging`. Check actual plan retention. Export an additional snapshot with `npx wrangler d1 export DB --remote --env staging --output backups/staging.sql` into an access-restricted directory. Encrypt it, transfer it to restricted backup storage and enforce retention. Never commit a snapshot or serve it as an asset. D1 recovery does not restore R2. Profile photos can be replaced by learners. Do not restore deleted photos or expose orphaned objects.
- Rehearse restores in a separate disposable database. For a local rehearsal use `npx wrangler d1 export DB --local --output .wrangler/rehearsal.sql`, then `npx wrangler d1 execute DB --local --persist-to .wrangler/recovery-check --file .wrangler/rehearsal.sql` with a fresh destination. Compare schema, migrations, sample counts and foreign keys. Confirm XP matches progress.xp plus 150 per completed student challenge by learner. Never test a restore over live data.
- On incidents stop writes, save the current bookmark and deployment version, and identify the last compatible code and schema. For an application-only issue roll the Worker back with `npx wrangler rollback --env staging` after checking the target. For data loss, review and authorize the exact restore point before any destructive operation. Revoke sessions and challenges after restoring, reapply privacy deletions, reconcile R2 references and validate data before reopening. Record recovery time, data gap and root cause.

## Reference material

[Worker best practices](https://developers.cloudflare.com/workers/best-practices/) · [Static asset routing](https://developers.cloudflare.com/workers/static-assets/routing/worker-script/) · [D1 batches](https://developers.cloudflare.com/d1/worker-api/d1-database/) · [Wrangler commands](https://developers.cloudflare.com/d1/cli-commands/) · [R2 bindings](https://developers.cloudflare.com/r2/api/workers/workers-api-reference/) · [Session guidance](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)
