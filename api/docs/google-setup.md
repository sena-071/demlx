# Google and email activation for staging

## Owner steps

1. Open [Google Cloud project creation](https://console.cloud.google.com/projectcreate) with the owner account. Create a dedicated DEMLX Academy Staging project. Do not enable billing or unrelated APIs.
2. Select the project in [Google Auth Platform](https://console.cloud.google.com/auth/overview). Choose Get Started. Under Branding enter DEMLX Academy Staging, a monitored support inbox and an owner-controlled developer contact. Do not claim a domain or publish an unverified address. If Google requests ownership verification, keep the app in Testing until it is complete.
3. Set Audience to External and publishing status to Testing. Add only the consenting Google test users. Under Data Access select only openid, email and profile. The last two may appear as userinfo.email and userinfo.profile. No offline access, Gmail, Drive or contacts are needed.
4. Go to [Clients](https://console.cloud.google.com/auth/clients), create a client of type Web application and name it DEMLX staging Worker. Leave Authorized JavaScript origins empty. The server exchanges the code. Under Authorized redirect URIs add this exact value without a trailing slash.

```text
https://backend.demlx-frontend-preview.pages.dev/api/v1/auth/google/callback
```

5. Store both values directly in Cloudflare Dashboard under Workers & Pages → demlx-staging → Settings → Variables and Secrets. Use Secret for both. Alternatively run the following from the backend worktree's `api/` directory and paste values only at the hidden prompts. Never put credentials in chat, command arguments, source files, screenshots or Vite. Secret changes can create a new staging Worker version.

```powershell
npx.cmd wrangler secret put GOOGLE_CLIENT_ID --env staging
npx.cmd wrangler secret put GOOGLE_CLIENT_SECRET --env staging
```

6. Check [provider availability](https://backend.demlx-frontend-preview.pages.dev/api/v1/auth/methods). A true flag only confirms settings. Claude must wire the POST initiation and fresh registration Turnstile token in the [contract](authentication.md) before enabling VITE_GOOGLE_AUTH. With the consenting test accounts verify registration, repeat login, cancellation, conflicting email, linking and preservation of progress. No administrator role is needed.

Use only the backend Pages alias for staging browser authentication. Do not use a changing deployment hash, the public review alias or the protected workers.dev host for the callback. The latter requires a private tester bearer. Local development uses a separate client with `https://localhost:8787/api/v1/auth/google/callback`, local TLS and ignored `.dev.vars`. Keep production disconnected. After explicit release approval, use a separate production Web client with authorized domain `demlx.tech`, application homepage `https://demlx.tech` and the single redirect URI `https://api.demlx.tech/api/v1/auth/google/callback`. Verify domain ownership in Search Console if requested. Enter only live privacy and terms links. Keep JavaScript origins empty for this server flow. Use separate Worker secrets and never add the production URI to the staging client.

## Cloudflare email

For new sender, alias and DNS activation follow the [official domain runbook](domain.md). For password registration and reset use the [revised screen contract](authentication.md).

At the audit there were no active Cloudflare domains or verified destinations. Workers Free can send only to verified destinations. Configure Email Sending on an owned domain and verify each consenting test inbox in Cloudflare. Keep the existing EMAIL binding. Set MAIL_FROM to an authorized sender and CONTACT_TO to a verified contact recipient as staging Worker secrets. The latter is for contact messages only. A domain alone does not enable unrestricted student email. Do not upgrade service.

Run `./scripts/test-staging.ps1 -Email` only after verifying a test inbox. Use the masked code prompt for real mailbox verification. Test new registration in a browser with Turnstile, then verify resend, expiration, recovery and revocation across two sessions. A provider message ID confirms acceptance. Verify actual receipt separately.

## Sources

Use [Google OpenID Connect](https://developers.google.com/identity/openid-connect/openid-connect), [server-side OAuth](https://developers.google.com/identity/protocols/oauth2/web-server), [Google identity verification](https://developers.google.com/identity/gsi/web/guides/verify-google-id-token) and [OAuth audience configuration](https://developers.google.com/workspace/guides/configure-oauth-consent). The live [discovery document](https://accounts.google.com/.well-known/openid-configuration) confirms S256. Recovery follows [OWASP recovery principles](https://cheatsheetseries.owasp.org/cheatsheets/Forgot_Password_Cheat_Sheet.html) for password and legacy mailbox recovery. See [Cloudflare Email limits](https://developers.cloudflare.com/email-service/platform/pricing/) and [Worker secrets](https://developers.cloudflare.com/workers/configuration/secrets/).
