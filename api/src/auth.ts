import { canSend, sendLetter } from "./mailer";
import { disposable } from "./access";
import { verifyTurnstile } from "./turnstile";
import { purgePrevious } from "./avatars";
import { z } from "zod";
import {
    api,
    open,
    sql,
    Problem,
    newId,
    mac,
    hash,
    ip,
    quota,
    requireThat,
    sessionView,
    input,
    seconds,
    nameField,
    type Ctx,
} from "./core";
import {
    currentDigest,
    credential,
    establish,
    issueCookie,
    ttl,
    welcome,
    logAuth,
} from "./sessions";

export const address = z.string().trim().toLowerCase().pipe(z.email().max(254));
export const tokenField = z
    .string()
    .min(1)
    .max(2048)
    .regex(/^[!-~]+$/);
export async function human(
    c: Ctx,
    token: string | undefined,
    action: "register" | "email_code" | "login" | "password_reset",
) {
    requireThat(token, 400, "turnstile_required");
    if (action === "register") await quota(c, "signup:" + ip(c), 20, 3600);
    await verifyTurnstile(c, token, action);
    const mark = await sql(
        c.env.DB,
        "INSERT OR IGNORE INTO quotas(bucket,n,expires) VALUES(?,1,unixepoch()+360)",
        await mac(c.env, "turnstile:" + token),
    ).run();
    requireThat(mark.meta.changes, 400, "turnstile_expired");
}
function otp() {
    let n: number;
    do {
        n = crypto.getRandomValues(new Uint32Array(1))[0]!;
    } while (n >= 4200000000);
    return String(n % 100000000).padStart(8, "0");
}
open.post("/auth/request", async (c) => {
    const { email, purpose, turnstileToken } = await input(
        c,
        z.strictObject({
            email: address,
            purpose: z.enum(["login", "recover"]).default("login"),
            turnstileToken: tokenField.optional(),
        }),
    );
    requireThat(canSend(c), 503, "email_unavailable");
    await quota(c, "send-ip:" + ip(c), 10, 600);
    // Preserve the rate-limited email-only sign-in request contract. Every
    // recovery request needs its own challenge. Registration verifies separately.
    if (purpose === "recover" || turnstileToken)
        await human(c, turnstileToken, "email_code");
    await quota(c, "send-email:" + email, 3, 900);
    await quota(c, "send-global", 500, 3600);
    const id = newId(),
        code = otp(),
        db = c.env.DB;
    const recovering = purpose === "recover";
    const proof = await mac(c.env, id + ":" + code);
    // No user lookup on this path. Always require a provider receipt before
    // storing a usable proof. A failed resend leaves the previous code intact.
    await logAuth(
        c,
        recovering ? "recovery_requested" : "code_requested",
        "email",
    ).run();
    try {
        await sendLetter(c, {
            to: email,
            subject: recovering
                ? "Recover your DEMLX account"
                : "Your DEMLX sign-in code",
            text:
                "Your DEMLX " +
                (recovering ? "recovery" : "sign-in") +
                " code is " +
                code +
                ". It expires in 10 minutes." +
                (recovering
                    ? " Using this code will sign out existing sessions."
                    : "") +
                " Never share it. If you did not request it, ignore this message.",
        });
    } catch {
        throw new Problem(503, "email_unavailable");
    }
    await db.batch([
        sql(db, "DELETE FROM challenges WHERE email=?", email),
        sql(
            db,
            "INSERT INTO challenges(id,email,proof,expires,purpose) VALUES(?,?,?,unixepoch()+600,?)",
            id,
            email,
            proof,
            purpose,
        ),
    ]);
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
                turnstileToken: tokenField.optional(),
            }),
        );
    await quota(c, "verify:" + ip(c), 30, 600);
    if (name && acceptTerms) await human(c, turnstileToken, "register");
    else
        requireThat(
            !name && !acceptTerms && !turnstileToken,
            400,
            "invalid_input",
        );
    const db = c.env.DB,
        proof = await mac(c.env, challengeId + ":" + code);
    const [, consumed] = await db.batch<{ email: string; purpose: string }>([
        sql(
            db,
            "UPDATE challenges SET tries=tries+1 WHERE id=? AND proof<>? AND expires>unixepoch() AND tries<5",
            challengeId,
            proof,
        ),
        sql(
            db,
            "DELETE FROM challenges WHERE id=? AND proof=? AND expires>unixepoch() AND tries<5 RETURNING email,purpose",
            challengeId,
            proof,
        ),
    ]);
    const verified = consumed!.results[0];
    requireThat(verified, 401, "invalid_code");
    const { email, purpose } = verified;
    const uid = newId(),
        raw = credential(),
        digest = await hash(raw);
    const ops: D1PreparedStatement[] = [];
    if (name && acceptTerms) {
        requireThat(purpose === "login", 400, "invalid_input");
        requireThat(!disposable(email), 400, "unsupported_email");
        ops.push(
            sql(
                db,
                "INSERT INTO users(id,email,name,handle,verified_at) VALUES(?,?,?,?,unixepoch()) ON CONFLICT(email) DO NOTHING",
                uid,
                email,
                name,
                "learner-" + uid.slice(0, 12),
            ),
            welcome(db, uid),
        );
    }
    if (purpose === "recover") {
        ops.push(
            sql(
                db,
                "DELETE FROM sessions WHERE uid=(SELECT id FROM users WHERE email=? AND email_login=1 AND disabled=0 AND NOT EXISTS(SELECT 1 FROM password_credentials WHERE uid=users.id))",
                email,
            ),
            sql(
                db,
                "INSERT INTO auth_events(event,method,uid) SELECT 'recovered','email',id FROM users WHERE email=? AND email_login=1 AND disabled=0 AND NOT EXISTS(SELECT 1 FROM password_credentials WHERE uid=users.id)",
                email,
            ),
        );
    }
    ops.push(
        sql(db, "DELETE FROM challenges WHERE email=?", email),
        sql(
            db,
            "UPDATE users SET verified_at=coalesce(verified_at,unixepoch()) WHERE email=? AND disabled=0 AND email_login=1 AND NOT EXISTS(SELECT 1 FROM password_credentials WHERE uid=users.id)",
            email,
        ),
        sql(
            db,
            "INSERT INTO sessions(digest,uid,expires,method) SELECT ?,id,unixepoch()+?,'email' FROM users WHERE email=? AND disabled=0 AND email_login=1 AND NOT EXISTS(SELECT 1 FROM password_credentials WHERE uid=users.id)",
            digest,
            ttl,
            email,
        ),
    );
    const user = await establish(c, ops, raw, digest, await currentDigest(c));
    if (!user) {
        // Only a proved mailbox can receive provider-specific guidance.
        const other = await sql(
            db,
            "SELECT email_login FROM users WHERE email=? AND disabled=0",
            email,
        ).first<{ email_login: number }>();
        throw new Problem(
            403,
            other
                ? other.email_login
                    ? "password_sign_in_required"
                    : "google_sign_in_required"
                : "registration_required_or_disabled",
        );
    }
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
    issueCookie(c, "", 0);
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
    issueCookie(c, "", 0);
    return c.body(null, 204);
});
