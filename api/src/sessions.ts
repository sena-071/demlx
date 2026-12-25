import { getCookie, setCookie } from "hono/cookie";
import { z } from "zod";
import {
    api,
    cookie,
    cookieFlags,
    hash,
    input,
    newId,
    sql,
    requireThat,
    seconds,
    quota,
    type Ctx,
    type User,
} from "./core";
import { admin } from "./access";

export const ttl = 7 * 86400;
export const credential = () => (newId() + newId()).replaceAll("-", "");
export async function currentDigest(c: Ctx) {
    const raw = getCookie(c, cookie);
    return raw?.length === 64 ? hash(raw) : null;
}
export function issueCookie(c: Ctx, value: string, maxAge = ttl) {
    setCookie(c, cookie, value, { ...cookieFlags, maxAge });
}
export function logAuth(
    c: Ctx,
    event: string,
    method: "google" | "email" | "session",
    uid: string | null = null,
) {
    return sql(
        c.env.DB,
        "INSERT INTO auth_events(event,method,uid) VALUES(?,?,?)",
        event,
        method,
        uid,
    );
}
export function welcome(db: D1Database, uid: string) {
    return sql(
        db,
        "INSERT INTO notifications(id,uid,kind,title,body) SELECT ?,id,'account','Welcome to DEMLX','Explore your learning path.' FROM users WHERE id=?",
        newId(),
        uid,
    );
}
// The caller conditionally inserts a new session in the same batch. Only
// invalidate a previous cookie after the replacement actually exists.
export async function establish(
    c: Ctx,
    ops: D1PreparedStatement[],
    raw: string,
    digest: string,
    previous: string | null,
) {
    const db = c.env.DB;
    ops.push(
        sql(
            db,
            "DELETE FROM sessions WHERE digest=? AND EXISTS(SELECT 1 FROM sessions WHERE digest=?)",
            previous,
            digest,
        ),
        sql(
            db,
            "SELECT u.*,s.created FROM users u JOIN sessions s ON u.id=s.uid WHERE s.digest=?",
            digest,
        ),
    );
    const user = (await db.batch<User>(ops)).at(-1)?.results[0];
    if (user) issueCookie(c, raw);
    return user;
}
api.post("/auth/rotate", async (c) => {
    await input(c, z.strictObject({}));
    await quota(c, "rotate:" + c.get("user").id, 10, 60);
    const raw = credential();
    const expires = await sql(
        c.env.DB,
        "UPDATE sessions SET digest=? WHERE digest=? AND expires>unixepoch() RETURNING expires",
        await hash(raw),
        c.get("digest"),
    ).first<number>("expires");
    requireThat(expires, 401, "sign_in_required");
    issueCookie(c, raw, Math.max(1, expires - seconds()));
    return c.body(null, 204);
});
api.get("/auth/providers", async (c) => {
    const row = await sql(
        c.env.DB,
        "SELECT email_login, EXISTS(SELECT 1 FROM password_credentials WHERE uid=users.id) AS password, EXISTS(SELECT 1 FROM google_identities WHERE uid=users.id) AS google FROM users WHERE id=?",
        c.get("user").id,
    ).first();
    requireThat(row, 401, "sign_in_required");
    return c.json({
        email: !!row.email_login,
        password: !!row.password,
        google: !!row.google,
    });
});
api.get("/admin/auth", async (c) => {
    admin(c);
    const [accounts, active, events] = await c.env.DB.batch<
        Record<string, unknown>
    >([
        c.env.DB.prepare(
            "SELECT count(*) AS total,count(verified_at) AS verificationRecorded,coalesce(sum(email_login),0) AS emailEnabled,(SELECT count(*) FROM password_credentials) AS passwordEnabled,(SELECT count(*) FROM google_identities) AS googleLinked FROM users",
        ),
        c.env.DB.prepare(
            "SELECT count(*) AS n FROM sessions WHERE expires>unixepoch()",
        ),
        c.env.DB.prepare(
            "SELECT method,event,count(*) AS n FROM auth_events WHERE at>unixepoch()-86400 GROUP BY method,event ORDER BY method,event",
        ),
    ]);
    return c.json({
        accounts: accounts!.results[0],
        activeSessions: active!.results[0]!.n,
        events24h: events!.results,
    });
});
