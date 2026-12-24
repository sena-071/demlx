import { Hono } from "hono";
import { api, type App, open, newId, Problem, requireThat, ip } from "./core";
import "./auth";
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
    requireThat(
        (await c.env.EDGE.limit({ key: ip(c) })).success,
        429,
        "rate_limited",
    );
    const url = new URL(c.req.url);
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
    if (!["GET", "HEAD"].includes(c.req.method)) {
        requireThat(
            c.req.header("origin") === url.origin,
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
app.onError((err, c) => {
    const issue = err instanceof Problem ? err : null;
    const status = issue?.status ?? 500,
        code = issue?.code ?? "internal_error";
    const requestId = c.get("requestId");
    if (status === 429 && !c.res.headers.has("Retry-After"))
        c.header("Retry-After", "60");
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
            ["sessions", "challenges", "quotas", "attempts"].map((table) =>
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
        await cleanup(env);
    },
} satisfies ExportedHandler<Env>;
