import type { Ctx } from "./core";

export const apex = "https://demlx.tech";
export const backend = "https://api.demlx.tech";
export const production = (c: Ctx) => c.env.STAGE === "production";
export const apiOrigin = (c: Ctx) =>
    production(c) ? backend : c.env.AUTH_ORIGIN;
export const siteOrigin = (c: Ctx) =>
    production(c) ? apex : c.env.AUTH_ORIGIN;
export const siteLocation = (c: Ctx, path: string) =>
    production(c) ? apex + path : path;

export function browserPolicy(c: Ctx, url: URL) {
    if (!production(c)) return;
    if (url.origin !== backend || !url.pathname.startsWith("/api/v1/"))
        return c.body(null, 404);
    c.header("Vary", "Origin");
    if (c.req.header("Origin") !== apex) return;
    c.header("Access-Control-Allow-Origin", apex);
    c.header("Access-Control-Allow-Credentials", "true");
    c.header(
        "Access-Control-Expose-Headers",
        "Retry-After, X-Request-Id, Content-Disposition",
    );
    if (c.req.method !== "OPTIONS") return;
    const method = c.req.header("Access-Control-Request-Method") ?? "";
    const headers = c.req.header("Access-Control-Request-Headers") ?? "";
    if (
        !["GET", "HEAD", "POST", "PUT", "PATCH", "DELETE"].includes(method) ||
        headers
            .split(",")
            .some((h) => h.trim() && h.trim().toLowerCase() !== "content-type")
    )
        return c.body(null, 403);
    c.header("Access-Control-Allow-Methods", method);
    c.header("Access-Control-Allow-Headers", "Content-Type");
    c.header("Access-Control-Max-Age", "600");
    return c.body(null, 204);
}
