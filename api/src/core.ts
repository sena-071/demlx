import { Hono, type Context } from "hono";
import { getCookie } from "hono/cookie";
import { z } from "zod";

export type User = {
    id: string;
    email: string;
    name: string;
    handle: string;
    bio: string;
    preferences: string;
    role: "student" | "admin";
    joined: number;
    avatar_key: string | null;
    xp: number;
    created: number;
};
export type App = {
    Bindings: Env;
    Variables: { user: User; requestId: string; digest: string };
};
export type Ctx = Context<App>;
export const open = new Hono<App>().basePath("/api/v1");
export const api = new Hono<App>().basePath("/api/v1");
api.use("*", async (c, next) => {
    await authenticate(c);
    await next();
});
export class Problem extends Error {
    constructor(
        readonly status:
            400 | 401 | 403 | 404 | 409 | 410 | 413 | 415 | 429 | 502 | 503,
        readonly code: string,
    ) {
        super(code);
    }
}
export function requireThat(
    test: unknown,
    status: Problem["status"],
    code: string,
): asserts test {
    if (!test) throw new Problem(status, code);
}
export const seconds = () => Math.floor(Date.now() / 1000);
export const iso = (n: number) => new Date(n * 1000).toISOString();
export const newId = () => crypto.randomUUID();
export const cookie = "__Host-demlx";
export const cookieFlags = {
    secure: true,
    httpOnly: true,
    sameSite: "Strict",
    path: "/",
} as const;
export const sql = (
    db: D1Database,
    q: string,
    ...values: (string | number | null)[]
) => db.prepare(q).bind(...values);

export async function bounded(
    stream: ReadableStream<Uint8Array> | null,
    limit: number,
) {
    requireThat(stream, 400, "missing_body");
    const reader = stream.getReader(),
        decoder = new TextDecoder("utf-8", { fatal: true });
    let n = 0,
        text = "";
    while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        n += value.byteLength;
        if (n > limit) {
            await reader.cancel();
            throw new Problem(413, "too_large");
        }
        text += decoder.decode(value, { stream: true });
    }
    return text + decoder.decode();
}
export async function input<T extends z.ZodType>(
    c: Ctx,
    schema: T,
    maxBytes = 32768,
): Promise<z.output<T>> {
    let value: unknown;
    try {
        value = JSON.parse(await bounded(c.req.raw.body, maxBytes));
    } catch (e) {
        if (e instanceof Problem) throw e;
        throw new Problem(400, "invalid_json");
    }
    const result = schema.safeParse(value);
    requireThat(result.success, 400, "invalid_input");
    return result.data;
}
const bytes = new TextEncoder();
const hex = (b: ArrayBuffer) =>
    Array.from(new Uint8Array(b), (x) => x.toString(16).padStart(2, "0")).join(
        "",
    );
export async function hash(s: string) {
    return hex(await crypto.subtle.digest("SHA-256", bytes.encode(s)));
}
export async function mac(env: Env, s: string) {
    requireThat(env.AUTH_SECRET?.length >= 32, 503, "auth_unavailable");
    const key = await crypto.subtle.importKey(
        "raw",
        bytes.encode(env.AUTH_SECRET),
        { name: "HMAC", hash: "SHA-256" },
        false,
        ["sign"],
    );
    return hex(await crypto.subtle.sign("HMAC", key, bytes.encode(s)));
}
export async function quota(c: Ctx, key: string, max: number, period: number) {
    const slot = Math.floor(seconds() / period);
    const r = await sql(
        c.env.DB,
        "INSERT INTO quotas(bucket,n,expires) VALUES(?,1,?) ON CONFLICT(bucket) DO UPDATE SET n=n+1 WHERE n<?",
        await mac(c.env, key + ":" + slot),
        (slot + 1) * period,
        max,
    ).run();
    if (!r.meta.changes) {
        c.header(
            "Retry-After",
            String(Math.max(1, (slot + 1) * period - seconds())),
        );
        throw new Problem(429, "rate_limited");
    }
}
export const ip = (c: Ctx) => c.req.header("CF-Connecting-IP") ?? "local";
export const sessionView = (u: User) => ({
    email: u.email,
    name: u.name,
    verified: true,
    role: u.role,
    at: u.created * 1000,
});
export async function authenticate(c: Ctx) {
    const raw = getCookie(c, cookie);
    requireThat(raw?.length === 64, 401, "sign_in_required");
    const digest = await hash(raw);
    const user = await sql(
        c.env.DB,
        "SELECT u.*,s.created FROM sessions s JOIN users u ON s.uid=u.id WHERE s.digest=? AND s.expires>unixepoch() AND u.disabled=0",
        digest,
    ).first<User>();
    requireThat(user, 401, "sign_in_required");
    c.set("digest", digest);
    c.set("user", user);
}
export const nameField = z
    .string()
    .trim()
    .min(2)
    .max(80)
    .regex(/^[^\p{Cc}\p{Cf}<>]+$/u);
export const defaults = {
    dailyGoal: 1,
    sidebarHidden: false,
    notifyReleases: true,
    notifyEvents: true,
    notifyDigest: false,
    pushAsked: false,
    showOnBoard: false,
    showBio: false,
};
export const prefs = (u: User): typeof defaults => ({
    ...defaults,
    ...JSON.parse(u.preferences),
});
