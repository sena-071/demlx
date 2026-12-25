# DEMLX domain handoff for Claude and the owner

The official domain is `demlx.tech`. This is a preparation runbook. There is no production build, attached production route or authorized cutover. Keep all three hosts out of public links until HTTPS, inboxes and the release have been verified. The browser preview stays on the Pages alias below. No student records move with a DNS change.

## Frontend handoff

| Environment | UI | API base | Google callback |
| --- | --- | --- | --- |
| Staging | https://backend.demlx-frontend-preview.pages.dev | /api/v1 | https://backend.demlx-frontend-preview.pages.dev/api/v1/auth/google/callback |
| Production after approval | https://demlx.tech | https://api.demlx.tech/api/v1 | https://api.demlx.tech/api/v1/auth/google/callback |

The protected staging Worker health endpoint is [here](https://demlx-staging.demlx-api.workers.dev/api/v1/health). Never ship its tester key. Staging Pages forwards relative requests through a service binding. All staging credentials, data and widgets remain separate.

The frontend handoff at `ce6d92f` still uses email codes. Update `web/src/services/auth.ts` for the password endpoints, replace GET Google navigation with POST and remove the client-controlled next parameter. Update SignIn, Register, SignInHelp and VerifyEmail and add the reset route. Keep legacy code sign-in available for old accounts. Record these changes in the frontend auth handoff.

1. Use one API client for every feature, including contact, files and downloads. Set the base from the deployment build, never a query string or local storage. Example for the two browser deployments below. Keep development on its own local proxy.
2. Use `credentials: "include"` and JSON for mutations. The API sets host-only Secure HttpOnly cookies. No Domain attribute, client bearer, JavaScript cookie handling or local storage is required. Read `/auth/session` after a redirect. Honor Retry-After. Only the exact HTTPS apex can make credentialed production requests. The preflight accepts Content-Type only.
3. Implement [authentication screens and types](authentication.md), including `/verify-email`, `/reset-password`, `/login`, and the successful `/path` landing page. Disable analytics and third-party scripts on email-link pages until fragments are scrubbed. Use POST to begin Google and navigate to the resulting Google URL. Keep provider UI conditional on `/auth/methods`. Never use a client secret.
4. For a future release set a separate public production Turnstile key for `demlx.tech`. Keep the current staging widget. Each form must use its documented action, including `contact`. Render challenges on the frontend host only. Never trust the success callback as proof that a message was delivered.
5. After release approval update canonical links, sitemap, social metadata, support links, legal pages and CSP connect-src to match the environment. Keep third-party access limited to required services such as Turnstile. No public email link until receipt is confirmed. Do not publish old demo contacts or a mailto to the sending identity.

```ts
const base = new Map([
  ["https://backend.demlx-frontend-preview.pages.dev", "/api/v1"],
  ["https://demlx.tech", "https://api.demlx.tech/api/v1"]
]).get(location.origin)
if (!base) throw new Error("Unconfigured deployment")
const result = await fetch(base + "/auth/session", {credentials: "include"})
```

## Delegation, DNS and TLS

1. Add `demlx.tech` as a full zone on **Free** in the existing [Cloudflare account](https://dash.cloudflare.com/). Wrangler zone read access cannot create it. Compare imported rows with current registrar records, keep legitimate MX/TXT and verification rows and omit parking, loopback and unknown web records. Do not use a placeholder origin for the apex or API. Save the two assigned nameservers. They are specific to this account and zone.
2. In [Namify / .TECH](https://cp.get.tech/), use the existing order for `demlx.tech` under Manage Orders. Open **Name Servers** and choose custom name servers. If DNSSEC is enabled, remove the old DS at the registrar and wait until it disappears from public DNS before changing delegation. Replace all prior nameservers with exactly the assigned pair and save. Do not enter them as child NS records or change account defaults. Complete any registrant email verification from Namify. [Registrar instructions](https://cp.get.tech/kb/servlet/KBServlet/faq455.html) and [Cloudflare delegation](https://developers.cloudflare.com/dns/zone-setups/full-setup/setup/).
3. Wait for Active. Run `node scripts/domain-status.mjs` from api. Confirm both public resolvers show the assigned NS. No site needs to be published for delegation. Later enable DNSSEC in Cloudflare and enter the **new** DS at the registrar. Verify resolution before and after. Keep [Universal SSL](https://developers.cloudflare.com/ssl/edge-certificates/universal-ssl/enable-universal-ssl/) enabled. Check CAA compatibility if issuance stalls. Use [Full (strict)](https://developers.cloudflare.com/ssl/origin-configuration/ssl-modes/full-strict/) and enable Always Use HTTPS once compatible edge certificates are active. Do not preload HSTS.
4. Keep the existing staging widget unchanged. Prepare a separate Managed widget with hostname `demlx.tech` and its own secret. [Turnstile hostname inheritance](https://developers.cloudflare.com/turnstile/additional-configuration/hostname-management/) also covers subdomains. The Worker checks the **exact** apex hostname, action, age and one-use proof independently. Never share the secret with the frontend.

### Only after explicit production release approval

- Attach the approved frontend project through [Pages custom domains](https://developers.cloudflare.com/pages/configuration/custom-domains/) at `demlx.tech`. Do not attach the preview project. Avoid a manually created bare CNAME to Pages.
- Bind `api.demlx.tech` to the separately configured production Worker through [Workers Custom Domains](https://developers.cloudflare.com/workers/configuration/routing/custom-domains/). It provisions proxied DNS and TLS. Use independent production secrets, D1, R2, quota state, Google client and widget. No stage-to-production copy. No production binding or deploy command is included in this handoff.
- Create a proxied `www` CNAME to the apex and a [Single Redirect](https://developers.cloudflare.com/rules/url-forwarding/examples/redirect-www-to-root/) with condition `http.host eq "www.demlx.tech"`, dynamic target `concat("https://demlx.tech", http.request.uri.path)`, 301, preserve query string enabled. Exclude API and staging. Verify HTTP and HTTPS, paths, query strings and absence of redirect loops. Test API health, cookies, preflight, email links and Google redirects before announcing access.

## Incoming email

Use [Cloudflare Email Routing](https://developers.cloudflare.com/email-service/get-started/) on the active zone. Verify the intended private destination through the inbox link. Keep it out of Git. Check for existing MX before enabling routing. Do not remove an existing mail service. Use the routing wizard's exact MX/SPF records. Maintain one SPF policy per hostname. Leave catch-all off.

| Address | Use |
| --- | --- |
| contact@demlx.tech | Explicit route to the verified owner inbox for public contact |
| support@demlx.tech | Explicit route to the verified support inbox, which may be the same verified destination |
| noreply@demlx.tech | Authenticated outbound From identity. Route unexpected replies to the verified support inbox. Never forward to itself |

Verify each alias with a real external message and inspect the destination. Routing provides inbound forwarding. It creates no SMTP credentials or sending entitlement.

## Transactional sending

Use the existing Cloudflare EMAIL binding for verified-inbox tests. [Workers Free](https://developers.cloudflare.com/email-service/platform/pricing/) restricts sending to account-verified destinations. A registered domain alone cannot deliver codes to arbitrary students. The second supported transport is [Resend Free](https://resend.com/pricing), currently 100 daily and 3,000 monthly. No account is enrolled by this code. Use a dedicated Free account without a payment method, overages, upgrades or add-ons. Check current limits first.

1. After delegation, verify the sender domain in [Resend Domains](https://resend.com/docs/dashboard/domains/introduction). Copy only the provider-issued DKIM, SPF and return-path records. Keep apex routing MX intact, using the separate return-path subdomain. Keep DNS-only records for mail. Disable tracking for sensitive links. Start DMARC monitoring with a single TXT at `_dmarc` such as `v=DMARC1; p=none` if absent. Review alignment before enforcement.
2. Select one transport. To enable Resend, issue a sending-only key limited to this domain and use Worker secrets on **demlx-staging**. Set `MAIL_FROM` to `noreply@demlx.tech` only after verification. Set `CONTACT_TO` to a verified receiving inbox. Use the Cloudflare-verified final destination when testing the native binding. Keep `RESEND_API_KEY` absent for native mail. No automatic fallback. Never enter secret values in command arguments, source, Vite or chat.

```powershell
npx.cmd wrangler secret put RESEND_API_KEY --env staging
npx.cmd wrangler secret put MAIL_FROM --env staging
npx.cmd wrangler secret put CONTACT_TO --env staging
```

3. Resend uses the [HTTPS send endpoint](https://resend.com/docs/api-reference/emails/send-email) with fixed host, manual redirects and a timeout. D1 reserves at most 85 attempts per UTC day and 2,600 per calendar month per database. A dedicated account is essential. Other apps, environments and inbound mail can share the provider's own cap. No automatic retries. Validate delivery in the mailbox, including SPF, DKIM and DMARC results, before publishing any addresses.
4. Use a consenting test student and real Turnstile for registration, duplicate registration, password reset, old-session rejection, change notice and contact. A 202 for registration or recovery acknowledges only intake. Contact requires provider acceptance. Neither confirms inbox receipt. Follow [Google setup](google-setup.md) for separate real OAuth tests.
