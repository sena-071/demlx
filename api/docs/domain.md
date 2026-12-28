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

## Incoming email and human correspondence

The intended provider is **Zoho Mail Forever Free**. Keep Cloudflare as authoritative DNS. Keep Cloudflare Email Routing off for this domain. Leave the current nameservers, website, SSL, API, staging bindings and unrelated records alone. Do not forward mail to a personal account. The following steps require authenticated provider confirmation.

1. Check [Zoho pricing](https://www.zoho.com/mail/zohomail-pricing.html) and the signed-in subscription. Proceed only with Forever Free for the organization, with a recurring total of $0, one domain and up to five users with 5 GB each. Stop on any trial, paid option or payment request. Do not add a sixth user. Account eligibility depends on data center. Use the organization name DEMLX Academy.
2. In [Zoho Mail Admin Console](https://mailadmin.zoho.com/), add `demlx.tech` and follow [Cloudflare one-click verification](https://www.zoho.com/mail/help/adminconsole/cloudflare.html). Select **Login to my DNS**, inspect the proposed changes and authorize only the required mail records. For manual verification, use only the account-specific host and value from Zoho. Keep verification CNAMEs DNS-only. Confirm ownership in the console. Never store verification values or keys in source control.
3. Create the private owner account with MFA, then separate mailboxes for contact, student support, partnerships and notifications. Count the initial organization user against the five-user cap. If an existing user occupies a seat, use an alias on a suitable non-administrative mailbox instead of exceeding the limit. Keep admin access private. Turn off catch-all, external forwarding and external Send As identities. Use individual passwords and MFA. Use webmail or the official Zoho Mail apps. Do not assume desktop IMAP, POP, ActiveSync or SMTP is available.
4. Configure the domain's MX priorities and destinations exactly as displayed under Email Configuration. Check for other MX providers first. For SPF maintain one policy at the apex. If another authorized sender exists, review and combine policies before publishing. Generate a 2048-bit DKIM selector in Zoho, publish its public TXT record, verify it and enable signing. For DMARC use the exact policy generated in the console for `_dmarc`, starting in monitoring mode. Use only a protected organizational report address if reports are enabled. Avoid personal addresses and forensic reports. Do not overwrite an existing policy without reviewing sender alignment.
5. Check both public resolvers using `node scripts/domain-status.mjs`. Supply the actual public selector as an optional argument, for example `node scripts/domain-status.mjs SELECTOR`. Counts only indicate publication. Check the actual values against the Zoho admin console and verify MX, SPF, DKIM and DMARC there. Never publish the site to test mail.

### Branding, access and acceptance

In [Send Mail As](https://www.zoho.com/mail/help/dynamic-from-address.html), set the default sender and display name for each mailbox. Use DEMLX Academy, DEMLX Student Support, DEMLX Administration, DEMLX Partnerships and DEMLX Notifications. Set the organization profile and [signature](https://www.zoho.com/mail/help/signatures.html) for each From address. Check the Reply-To, avatar, new-message signature and reply signature on both desktop and mobile. Keep personal information out of signatures. Leave the private mailbox out of public listings.

Use [Zoho Mail](https://mail.zoho.com/) on the computer and the official Zoho Mail app on the phone. Sign in with the full primary mailbox address and MFA. An alias uses the parent mailbox login. Do not publish an address until its test has passed.

- Use an approved external test inbox and distinct, non-sensitive subjects. Verify incoming messages and replies using the correct independent mailbox. Test each outbound identity and the actual return address. Never send an external test from the private account without the owner's authorization.
- Inspect the original delivered message in the receiving system. Check the recipient server's Authentication-Results for SPF, DKIM and DMARC passes and domain alignment. Check From, Sender, Reply-To, Return-Path, Message-ID, Received, custom headers, quoted history, HTML and plain text for personal identifiers. Keep raw messages and authentication material out of logs and Git. MX presence or a provider receipt alone cannot establish success.
- [Zoho Mail usage policy](https://www.zoho.com/mail/help/usage-policy.html) excludes transactional and automated sends. Reserve the notification identity. Do not configure Zoho mailbox credentials, SMTP, app passwords or API keys in the Worker. Keep automation disabled until a separately approved zero-cost transactional sender is verified. Student verification and password reset require actual delivery tests.

## Transactional sending

Use the existing Cloudflare EMAIL binding for verified-inbox tests. [Workers Free](https://developers.cloudflare.com/email-service/platform/pricing/) restricts sending to account-verified destinations. A registered domain alone cannot deliver codes to arbitrary students. The second supported transport is [Resend Free](https://resend.com/pricing), currently 100 daily and 3,000 monthly. No account is enrolled by this code. Use a dedicated Free account without a payment method, overages, upgrades or add-ons. Check current limits first.

1. After delegation, verify the sender domain in [Resend Domains](https://resend.com/docs/dashboard/domains/introduction). Copy only the provider-issued DKIM, SPF and return-path records. Keep Zoho apex MX intact, using the separate return-path subdomain. Keep DNS-only records for mail. Disable tracking for sensitive links. Keep the single Zoho-generated DMARC policy at the apex domain `_dmarc` label. Review alignment before enforcement.
2. Select one transport. To enable Resend, issue a sending-only key limited to this domain and use Worker secrets on **demlx-staging**. Set `MAIL_FROM` to `noreply@demlx.tech` only after verification. Set `CONTACT_TO` to a verified receiving inbox. Use the Cloudflare-verified final destination when testing the native binding. Keep `RESEND_API_KEY` absent for native mail. No automatic fallback. Never enter secret values in command arguments, source, Vite or chat.

```powershell
npx.cmd wrangler secret put RESEND_API_KEY --env staging
npx.cmd wrangler secret put MAIL_FROM --env staging
npx.cmd wrangler secret put CONTACT_TO --env staging
```

3. Resend uses the [HTTPS send endpoint](https://resend.com/docs/api-reference/emails/send-email) with fixed host, manual redirects and a timeout. D1 reserves at most 85 attempts per UTC day and 2,600 per calendar month per database. A dedicated account is essential. Other apps, environments and inbound mail can share the provider's own cap. No automatic retries. Validate delivery in the mailbox, including SPF, DKIM and DMARC results, before publishing any addresses.
4. Use a consenting test student and real Turnstile for registration, duplicate registration, password reset, old-session rejection, change notice and contact. A 202 for registration or recovery acknowledges only intake. Contact requires provider acceptance. Neither confirms inbox receipt. Follow [Google setup](google-setup.md) for separate real OAuth tests.
