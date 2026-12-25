import { z } from "zod";
import { address, human, tokenField } from "./auth";
import { disposable } from "./access";
import {
    api,
    open,
    hash,
    mac,
    ip,
    input,
    newId,
    quota,
    requireThat,
    nameField,
    sessionView,
    sql,
    type Ctx,
} from "./core";
import {
    currentDigest,
    credential,
    establish,
    issueCookie,
    logAuth,
    ttl,
    welcome,
} from "./sessions";
import { siteOrigin } from "./domain";
import { canSend, sendLetter } from "./mailer";

const encoder = new TextEncoder();
const token = z.string().regex(/^[a-f0-9]{64}$/);
const supplied = z
    .string()
    .min(1)
    .max(256)
    .refine((s) => !/[\p{Cs}]/u.test(s))
    .transform((s) => s.normalize("NFC"));
const password = supplied.refine((s) => {
    const size = Array.from(s).length;
    return (
        size >= 15 &&
        size <= 128 &&
        s.trim().length > 0 &&
        !/^(?:password\d*|(?:1234567890?)+\d*|qwertyuiop\w*|letmein\d*|demlx(?:academy)?\d*|(.)(?:\1)+)$/iu.test(
            s,
        )
    );
});
const start = z.strictObject({ email: address, turnstileToken: tokenField });
const registration = start.extend({
    name: nameField,
    password,
    acceptTerms: z.literal(true),
});
type Registration = z.output<typeof registration>;
type Secret = { salt: string; verifier: string };
const same = (a: string, b: string) =>
    crypto.subtle.timingSafeEqual(encoder.encode(a), encoder.encode(b));

// Version 1. Pre-hash with a domain-separated HMAC held outside D1.
// Hosted Workers cap each native PBKDF2 operation at 100,000 iterations.
// The secret HMAC also protects verifiers exposed by a D1-only compromise.
async function derive(c: Ctx, value: string, salt: string) {
    const material = await mac(c.env, "password:v1:" + value);
    const key = await crypto.subtle.importKey(
        "raw",
        encoder.encode(material),
        "PBKDF2",
        false,
        ["deriveBits"],
    );
    const bits = await crypto.subtle.deriveBits(
        {
            name: "PBKDF2",
            hash: "SHA-256",
            salt: encoder.encode(salt),
            iterations: 100000,
        },
        key,
        256,
    );
    return Array.from(new Uint8Array(bits), (n) =>
        n.toString(16).padStart(2, "0"),
    ).join("");
}

async function newSecret(c: Ctx, value: string) {
    const salt = credential();
    return { salt, verifier: await derive(c, value, salt) };
}

async function deliver(c: Ctx, email: string, signup?: Registration) {
    const db = c.env.DB;
    const existing = await sql(
        db,
        `SELECT u.id,u.disabled,u.email_login,p.salt FROM users u
        LEFT JOIN password_credentials p ON p.uid=u.id WHERE u.email=?`,
        email,
    ).first<{
        id: string;
        disabled: number;
        email_login: number;
        salt: string | null;
    }>();
    if (
        signup
            ? !!existing
            : !existing || existing.disabled || !existing.email_login
    )
        return;
    const purpose = signup ? "register" : "reset";
    const raw = credential(),
        digest = await hash(raw);
    const secret = signup ? await newSecret(c, signup.password) : null;
    const url =
        siteOrigin(c) +
        (signup ? "/verify-email" : "/reset-password") +
        "#token=" +
        raw;
    await sendLetter(c, {
        to: email,
        subject: signup
            ? "Verify your DEMLX email"
            : "Reset your DEMLX password",
        text:
            (signup
                ? "Confirm your email and re-enter the password you chose"
                : "Choose a new DEMLX password") +
            " using this private link within 15 minutes:\n" +
            url +
            "\nIf you did not request this, ignore it. Never share the link.",
    });
    // A failed resend must leave the previous proof intact. Recheck identity
    // and credential generation after provider I/O to prevent a stale grant.
    await sql(
        db,
        `INSERT INTO password_links(digest,purpose,email,uid,name,salt,verifier,expires)
        SELECT ?,?,?,?,?,?,?,unixepoch()+900 WHERE
        (?='register' AND NOT EXISTS(SELECT 1 FROM users WHERE email=?)) OR
        (?='reset' AND EXISTS(SELECT 1 FROM users u LEFT JOIN password_credentials p ON p.uid=u.id
          WHERE u.id=? AND u.email=? AND u.email_login=1 AND u.disabled=0 AND p.salt IS ?))
        ON CONFLICT(email,purpose) DO UPDATE SET digest=excluded.digest,uid=excluded.uid,name=excluded.name,
        salt=excluded.salt,verifier=excluded.verifier,expires=excluded.expires`,
        digest,
        purpose,
        email,
        existing?.id ?? null,
        signup?.name ?? null,
        secret?.salt ?? null,
        secret?.verifier ?? null,
        purpose,
        email,
        purpose,
        existing?.id ?? null,
        email,
        existing?.salt ?? null,
    ).run();
}

async function requestLink(
    c: Ctx,
    body: z.output<typeof start> | Registration,
) {
    const { email, turnstileToken } = body;
    const signup = "password" in body ? body : undefined;
    requireThat(
        canSend(c) && siteOrigin(c)?.startsWith("https://"),
        503,
        "email_unavailable",
    );
    if (signup) requireThat(!disposable(email), 400, "unsupported_email");
    await quota(c, "send-ip:" + ip(c), 10, 600);
    await human(c, turnstileToken, signup ? "register" : "password_reset");
    await quota(c, "send-email:" + email, 3, 900);
    await quota(c, "send-global", 500, 3600);
    await logAuth(
        c,
        signup ? "registration_requested" : "reset_requested",
        "email",
    ).run();
    // Decouple account lookup and provider timing from the public response.
    c.executionCtx.waitUntil(
        deliver(c, email, signup).catch(async () => {
            await logAuth(c, "link_delivery_failed", "email").run();
        }),
    );
    return c.json({ status: "received" }, 202);
}
open.post("/auth/register", async (c) =>
    requestLink(c, await input(c, registration)),
);
open.post("/auth/password/forgot", async (c) =>
    requestLink(c, await input(c, start)),
);

open.post("/auth/register/verify", async (c) => {
    const body = await input(c, z.strictObject({ token, password: supplied }));
    await quota(c, "verify:" + ip(c), 30, 600);
    const db = c.env.DB,
        digest = await hash(body.token);
    const link = await sql(
        db,
        "SELECT salt,verifier FROM password_links WHERE digest=? AND purpose='register' AND expires>unixepoch()",
        digest,
    ).first<Secret>();
    requireThat(link, 401, "invalid_link");
    await quota(c, "registration-proof:" + digest, 5, 900);
    requireThat(
        same(await derive(c, body.password, link.salt), link.verifier),
        401,
        "invalid_link",
    );
    const uid = newId();
    // Require possession of both the registration password and the mailbox.
    // Never attach the proposed password to an existing ID.
    const [, created] = await db.batch([
        sql(
            db,
            `INSERT INTO users(id,email,name,handle,verified_at)
            SELECT ?,email,name,?,unixepoch() FROM password_links
            WHERE digest=? AND purpose='register' AND expires>unixepoch()
            ON CONFLICT(email) DO NOTHING`,
            uid,
            "learner-" + uid.slice(0, 12),
            digest,
        ),
        sql(
            db,
            `INSERT INTO password_credentials(uid,salt,verifier)
            SELECT u.id,l.salt,l.verifier FROM users u JOIN password_links l ON l.email=u.email
            WHERE u.id=? AND l.digest=? AND l.purpose='register'`,
            uid,
            digest,
        ),
        welcome(db, uid),
    ]);
    requireThat(created?.meta.changes, 401, "invalid_link");
    return c.body(null, 204);
});

open.post("/auth/login", async (c) => {
    const { email, password, turnstileToken } = await input(
        c,
        start.extend({ password: supplied }),
    );
    await quota(c, "login-ip:" + ip(c), 25, 600);
    await human(c, turnstileToken, "login");
    await quota(c, "login-email:" + email, 8, 900);
    const db = c.env.DB;
    const account = await sql(
        db,
        `SELECT p.uid,p.salt,p.verifier FROM password_credentials p JOIN users u ON u.id=p.uid
        WHERE u.email=? AND u.email_login=1 AND u.disabled=0 AND u.verified_at IS NOT NULL`,
        email,
    ).first<Secret & { uid: string }>();
    const candidate = await derive(c, password, account?.salt ?? credential());
    requireThat(
        same(candidate, account?.verifier ?? credential()) && account,
        401,
        "invalid_credentials",
    );
    const raw = credential(),
        digest = await hash(raw);
    const user = await establish(
        c,
        [
            sql(
                db,
                `INSERT INTO sessions(digest,uid,expires,method)
        SELECT ?,p.uid,unixepoch()+?,'email' FROM password_credentials p JOIN users u ON u.id=p.uid
        WHERE p.uid=? AND p.salt=? AND u.disabled=0 AND u.email_login=1 AND u.email=? AND u.verified_at IS NOT NULL`,
                digest,
                ttl,
                account.uid,
                account.salt,
                email,
            ),
        ],
        raw,
        digest,
        await currentDigest(c),
    );
    requireThat(user, 401, "invalid_credentials");
    return c.json(sessionView(user));
});

function confirmed(c: Ctx, email: string, uid: string) {
    issueCookie(c, "", 0);
    c.executionCtx.waitUntil(
        sendLetter(c, {
            to: email,
            subject: "DEMLX password changed",
            text: "Your DEMLX password changed. All previous sessions have been signed out. If this was unexpected, recover your account immediately and contact DEMLX support.",
        }).catch(async () => {
            await logAuth(c, "password_notice_failed", "email", uid).run();
        }),
    );
    return c.body(null, 204);
}

open.post("/auth/password/reset", async (c) => {
    const body = await input(c, z.strictObject({ token, password }));
    await quota(c, "reset:" + ip(c), 20, 600);
    const db = c.env.DB,
        digest = await hash(body.token);
    const eligible = `SELECT u.id,u.email FROM password_links l JOIN users u ON u.id=l.uid AND u.email=l.email
        WHERE l.digest=? AND l.purpose='reset' AND l.expires>unixepoch() AND u.email_login=1 AND u.disabled=0`;
    const target = await sql(db, eligible, digest).first<{
        id: string;
        email: string;
    }>();
    requireThat(target, 401, "invalid_link");
    const secret = await newSecret(c, body.password);
    // The trigger consumes all outstanding proofs and revokes all sessions
    // in the same write transaction. A concurrent redemption has no input row.
    const [result] = await db.batch([
        sql(
            db,
            `INSERT INTO password_credentials(uid,salt,verifier)
            SELECT id,?,? FROM (${eligible}) WHERE id=?
            ON CONFLICT(uid) DO UPDATE SET salt=excluded.salt,verifier=excluded.verifier,changed=unixepoch()`,
            secret.salt,
            secret.verifier,
            digest,
            target.id,
        ),
        sql(
            db,
            `UPDATE users SET verified_at=coalesce(verified_at,unixepoch())
            WHERE id=? AND EXISTS(SELECT 1 FROM password_credentials WHERE uid=users.id AND salt=?)`,
            target.id,
            secret.salt,
        ),
        sql(
            db,
            `INSERT INTO auth_events(event,method,uid)
            SELECT 'password_reset','email',uid FROM password_credentials WHERE uid=? AND salt=?`,
            target.id,
            secret.salt,
        ),
    ]);
    requireThat(result?.meta.changes, 401, "invalid_link");
    return confirmed(c, target.email, target.id);
});

api.post("/auth/password/change", async (c) => {
    const body = await input(
        c,
        z.strictObject({ currentPassword: supplied, password }),
    );
    const { id, email } = c.get("user"),
        db = c.env.DB;
    await quota(c, "change:" + id, 5, 900);
    const row = await sql(
        db,
        "SELECT salt,verifier FROM password_credentials WHERE uid=?",
        id,
    ).first<Secret>();
    requireThat(
        row &&
            same(await derive(c, body.currentPassword, row.salt), row.verifier),
        401,
        "invalid_credentials",
    );
    requireThat(body.password !== body.currentPassword, 400, "invalid_input");
    const secret = await newSecret(c, body.password);
    const result = await sql(
        db,
        `UPDATE password_credentials SET salt=?,verifier=?,changed=unixepoch()
        WHERE uid=? AND salt=? AND EXISTS(SELECT 1 FROM sessions s JOIN users u ON u.id=s.uid
        WHERE s.uid=? AND u.disabled=0 AND u.email_login=1 AND s.digest=? AND s.expires>unixepoch())`,
        secret.salt,
        secret.verifier,
        id,
        row.salt,
        id,
        c.get("digest"),
    ).run();
    requireThat(result.meta.changes, 401, "sign_in_required");
    return confirmed(c, email, id);
});
