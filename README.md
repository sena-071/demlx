# DEMLX Academy

This branch adds the Cloudflare backend to the existing DEMLX frontend. Start with the [API contract for Claude Code](api/docs/contract.md), [operations guide](api/docs/operations.md) and [frontend notes](web/README.md). The notes under web describe the original demo. The Worker contract governs backend integration.

## Local development

Use Node.js 24 with npm. From the repository root, run

```sh
npm run setup
npm run build
npm --prefix api run migrate
npm test
```

Create ignored `api/.dev.vars` as described in the operations guide before interactive sign-in. Start the local Worker using `npm run dev:api`. Run `npm run dev` separately for the frontend demo. Automated tests use disposable local storage and mocked outbound services and require no production account.

## Ownership and scope

- The Worker, D1 migrations, R2 avatar storage, validation, tests and deployment configuration live in `api/`.
- Claude Code owns `web/`. The backend imports its existing course files at build time. The Cloudflare assets pipeline copies only approved static files and emits a redacted catalog. Deploy only through the Worker configuration.
- The archived [schema notes](legacy/SCHEMA_REFERENCE.md), historical content snapshots and vanilla frontend are retained for reference. No legacy process or database runs in this application.
- The frontend still simulates sign-in and local progress until its services adopt the contract. Do not cut over the live site before integration tests against staging and production approval.
