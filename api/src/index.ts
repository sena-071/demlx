import { Hono } from "hono";
import { api, type App, open, newId, Problem, requireThat, ip } from "./core";
import "./auth";
import "./passwords";
import { browserPolicy, production, apex } from "./domain";
import "./google";
import { logAuth } from "./sessions";
import "./contact";
import "./account";
import { cleanup } from "./avatars";
import "./library";
import "./certificates";
import "./learning";
import "./quizzes";
import "./mentor";
import "./admin";
import "./community";

const app = new Hono<App>();
app.use("*", async (c, next) => {
    const requestId = newId(),
        start = Date.now();
    c.set("requestId", requestId);
    c.header("X-Request-Id", requestId);
    c.header("Cache-Control", "private, no-store");
    c.header("X-Content-Type-Options", "nosniff");
    c.header("Referrer-Policy", "no-referrer");
    c.header("Cross-Origin-Resource-Policy", "same-origin");
    if (!(await c.env.EDGE.limit({ key: ip(c) })).success) {
        c.header("Retry-After", "60");
        return c.json({ error: { code: "rate_limited", requestId } }, 429);
    }
    const url = new URL(c.req.url);
    const preflight = browserPolicy(c, url);
    if (preflight) return preflight;
    const allowedOrigin = production(c) ? apex : url.origin;
    // Service binding preserves the original Pages URL. Direct requests to
    // workers.dev still need the tester bearer, even with a forged Origin.
    const previewContact =
        url.pathname === "/api/v1/contact" &&
        c.req.method === "POST" &&
        /^https:\/\/(?:frontend|[0-9a-f]{8})\.demlx-frontend-preview\.pages\.dev$/.test(
            url.origin,
        );
    if (
        c.env.STAGE === "staging" &&
        !previewContact &&
        !(
            url.origin === c.env.AUTH_ORIGIN &&
            url.pathname.startsWith("/api/v1/")
        ) &&
        !(
            c.req.method === "GET" &&
            (url.pathname === "/api/v1/health" ||
                /^\/api\/v1\/certificates\/[a-f0-9-]{36}$/.test(url.pathname))
        )
    ) {
        const token = c.env.STAGING_TOKEN;
        const provided = c.req.header("Authorization") ?? "";
        const encoder = new TextEncoder();
        const expected = encoder.encode("Bearer " + token);
        const actual = encoder.encode(provided);
        requireThat(
            token &&
                token.length >= 32 &&
                expected.length === actual.length &&
                crypto.subtle.timingSafeEqual(expected, actual),
            403,
            "staging_access_required",
        );
        if (
            c.req.method === "GET" &&
            !url.pathname.startsWith("/api/") &&
            url.pathname !== "/api"
        ) {
            // Do not forward test credentials or account cookies to the asset binding.
            const asset = await c.env.ASSETS.fetch(new Request(url));
            const response = new Response(asset.body, asset);
            response.headers.set("Cache-Control", "private, no-store");
            response.headers.set("X-Robots-Tag", "noindex");
            return response;
        }
    }
    // The staging Pages service binding keeps the browser on its own
    // origin. No credentialed cross-site requests or wildcard CORS.
    if (
        url.pathname.startsWith("/api/v1/") &&
        c.req.header("origin") &&
        url.pathname !== "/api/v1/auth/google/callback"
    ) {
        requireThat(
            c.req.header("origin") === allowedOrigin,
            403,
            "invalid_origin",
        );
    }
    if (!["GET", "HEAD"].includes(c.req.method)) {
        requireThat(
            c.req.header("origin") === allowedOrigin,
            403,
            "invalid_origin",
        );
        requireThat(
            c.req
                .header("content-type")
                ?.split(";")[0]
                ?.trim()
                .toLowerCase() === "application/json",
            415,
            "json_required",
        );
        requireThat(
            !c.req.header("content-encoding"),
            415,
            "unsupported_encoding",
        );
    }
    await next();
    console.log(
        JSON.stringify({
            requestId,
            method: c.req.method,
            status: c.res.status,
            ms: Date.now() - start,
        }),
    );
});
app.onError(async (err, c) => {
    const issue = err instanceof Problem ? err : null;
    const status = issue?.status ?? 500,
        code = issue?.code ?? "internal_error";
    const requestId = c.get("requestId");
    if (status === 429 && !c.res.headers.has("Retry-After"))
        c.header("Retry-After", "60");
    const path = new URL(c.req.url).pathname;
    if (
        path.startsWith("/api/v1/auth/") &&
        ![
            "sign_in_required",
            "auth_unavailable",
            "email_unavailable",
            "google_unavailable",
            "internal_error",
        ].includes(code) &&
        code !== "staging_access_required"
    ) {
        // Fixed event names only. Do not record addresses, codes or request URLs.
        const method = path.includes("/google/")
            ? "google"
            : /\/(password\/|register|login|verify|request)/.test(path)
              ? "email"
              : "session";
        await logAuth(c, code, method)
            .run()
            .catch(() => undefined);
    }
    if (status >= 500)
        console.error(JSON.stringify({ requestId, status, code }));
    return c.json({ error: { code, requestId } }, status);
});
app.notFound((c) =>
    c.json(
        { error: { code: "not_found", requestId: c.get("requestId") } },
        404,
    ),
);
app.get("/api/v1/health", async (c) => {
    await c.env.DB.prepare("SELECT id FROM users LIMIT 1").first();
    return c.json({ status: "ok" });
});
app.route("/", open);
app.route("/", api);
export default {
    fetch(request, env, ctx) {
        return app.fetch(request, env, ctx);
    },
    async scheduled(_event, env) {
        const db = env.DB;
        await db.batch(
            [
                "sessions",
                "challenges",
                "quotas",
                "attempts",
                "oauth_flows",
                "password_links",
            ].map((table) =>
                db.prepare(
                    "DELETE FROM " +
                        table +
                        " WHERE rowid IN (SELECT rowid FROM " +
                        table +
                        " WHERE expires < unixepoch() LIMIT 5000)",
                ),
            ),
        );
        await db
            .prepare(
                "UPDATE mentor_usage SET state='FAILED',finished=unixepoch() WHERE state='RESERVED' AND ts<=unixepoch()-60",
            )
            .run();
        await db
            .prepare(
                "DELETE FROM auth_events WHERE seq IN (SELECT seq FROM auth_events WHERE at<unixepoch()-7776000 LIMIT 5000)",
            )
            .run();
        await cleanup(env);
    },
} satisfies ExportedHandler<Env>;
