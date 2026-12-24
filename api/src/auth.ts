import { disposable } from "./access";
import { verifyTurnstile } from "./turnstile";
import { purgePrevious } from "./avatars";
import { setCookie } from "hono/cookie";
import { z } from "zod";
import {
    api,
    Problem,
    open,
    mac,
    hash,
    ip,
    quota,
    requireThat,
    sessionView,
    sql,
    newId,
    cookie,
    cookieFlags,
    input,
    seconds,
    nameField,
    type User,
} from "./core";

const ttl = 7 * 86400;
function otp() {
    let n: number;
    do {
        n = crypto.getRandomValues(new Uint32Array(1))[0]!;
    } while (n >= 4200000000);
    return String(n % 100000000).padStart(8, "0");
}
open.post("/auth/request", async (c) => {
    const { email } = await input(
        c,
        z.strictObject({ email: z.email().max(254).toLowerCase() }),
    );
    requireThat(c.env.MAIL_FROM, 503, "email_unavailable");
    await quota(c, "send-ip:" + ip(c), 10, 600);
    await quota(c, "send-email:" + email, 3, 900);
    await quota(c, "send-global", 500, 3600);
    const id = newId(),
        code = otp(),
        db = c.env.DB;
    await sql(
        db,
        "INSERT INTO challenges(id,email,proof,expires) VALUES(?,?,?,?)",
        id,
        email,
        await mac(c.env, id + ":" + code),
        seconds() + 600,
    ).run();
    try {
        await c.env.EMAIL.send({
            from: c.env.MAIL_FROM,
            to: email,
            subject: "Your DEMLX sign-in code",
            text:
                "Your DEMLX code is " +
                code +
                ". It expires in 10 minutes. Never share this code. If you did not request it, ignore this message.",
        });
    } catch {
        await sql(db, "DELETE FROM challenges WHERE id=?", id).run();
        throw new Problem(503, "email_unavailable");
    }
    return c.json({ challengeId: id, expiresIn: 600 }, 202);
});
open.post("/auth/verify", async (c) => {
    const { challengeId, code, name, acceptTerms, turnstileToken } =
        await input(
            c,
            z.strictObject({
                challengeId: z.uuid(),
                code: z.string().regex(/^\d{8}$/),
                name: nameField.optional(),
                acceptTerms: z.literal(true).optional(),
                turnstileToken: z
                    .string()
                    .min(1)
                    .max(2048)
                    .regex(/^[!-~]+$/)
                    .optional(),
            }),
        );
    await quota(c, "verify:" + ip(c), 30, 600);
    const registering = !!(name && acceptTerms);
    if (registering) {
        requireThat(turnstileToken, 400, "turnstile_required");
        await quota(c, "signup:" + ip(c), 20, 3600);
        await verifyTurnstile(c, turnstileToken, "register");
        const mark = await sql(
            c.env.DB,
            "INSERT OR IGNORE INTO quotas(bucket,n,expires) VALUES(?,1,unixepoch()+360)",
            await mac(c.env, "turnstile:" + turnstileToken),
        ).run();
        requireThat(mark.meta.changes, 400, "turnstile_expired");
    } else
        requireThat(
            !turnstileToken && !name && !acceptTerms,
            400,
            "invalid_input",
        );
    const db = c.env.DB,
        proof = await mac(c.env, challengeId + ":" + code);
    // Both failed guesses and successful consumption are serialized by D1.
    const [, consumed] = await db.batch<{ email: string }>([
        sql(
            db,
            "UPDATE challenges SET tries=tries+1 WHERE id=? AND proof<>? AND tries<5",
            challengeId,
            proof,
        ),
        sql(
            db,
            "DELETE FROM challenges WHERE id=? AND proof=? AND expires>unixepoch() AND tries<5 RETURNING email",
            challengeId,
            proof,
        ),
    ]);
    const email = consumed!.results[0]?.email;
    requireThat(email, 401, "invalid_code");
    const uid = newId(),
        raw = (newId() + newId()).replaceAll("-", ""),
        digest = await hash(raw);
    const ops: D1PreparedStatement[] = [];
    if (name && acceptTerms) {
        requireThat(!disposable(email), 400, "unsupported_email");
        ops.push(
            sql(
                db,
                "INSERT INTO users(id,email,name,handle) VALUES(?,?,?,?) ON CONFLICT(email) DO NOTHING",
                uid,
                email,
                name,
                "learner-" + uid.slice(0, 12),
            ),
            sql(
                db,
                "INSERT INTO notifications(id,uid,kind,title,body) SELECT ?,id,'account','Welcome to DEMLX','Explore your learning path.' FROM users WHERE id=?",
                newId(),
                uid,
            ),
        );
    }
    ops.push(
        sql(db, "DELETE FROM challenges WHERE email=?", email),
        sql(
            db,
            "INSERT INTO sessions(digest,uid,expires) SELECT ?,id,? FROM users WHERE email=? AND disabled=0",
            digest,
            seconds() + ttl,
            email,
        ),
        sql(
            db,
            "SELECT u.*,s.created FROM users u JOIN sessions s ON u.id=s.uid WHERE s.digest=?",
            digest,
        ),
    );
    const user = (await db.batch<User>(ops)).at(-1)?.results[0];
    requireThat(user, 403, "registration_required_or_disabled");
    setCookie(c, cookie, raw, { ...cookieFlags, maxAge: ttl });
    return c.json(sessionView(user));
});

api.get("/auth/session", (c) => c.json(sessionView(c.get("user"))));
api.post("/auth/logout", async (c) => {
    const { all } = await input(
        c,
        z.strictObject({ all: z.boolean().optional() }),
    );
    const db = c.env.DB;
    if (all)
        await sql(
            db,
            "DELETE FROM sessions WHERE uid=?",
            c.get("user").id,
        ).run();
    else
        await sql(
            db,
            "DELETE FROM sessions WHERE digest=?",
            c.get("digest"),
        ).run();
    setCookie(c, cookie, "", { ...cookieFlags, maxAge: 0 });
    return c.body(null, 204);
});
api.delete("/account", async (c) => {
    await input(c, z.strictObject({ confirm: z.literal("DELETE") }));
    const u = c.get("user");
    requireThat(seconds() - u.created < 300, 403, "reauthenticate");
    await c.env.DB.batch([
        sql(c.env.DB, "DELETE FROM challenges WHERE email=?", u.email),
        sql(c.env.DB, "DELETE FROM users WHERE id=?", u.id),
    ]);
    await purgePrevious(c.env, u.avatar_key);
    setCookie(c, cookie, "", { ...cookieFlags, maxAge: 0 });
    return c.body(null, 204);
});
