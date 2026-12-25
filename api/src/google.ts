import { apiOrigin, siteLocation } from "./domain";
import { canSend } from "./mailer";
import { getCookie, setCookie } from "hono/cookie";
import { createRemoteJWKSet, jwtVerify, base64url } from "jose";
import { z } from "zod";
import { address, human, tokenField } from "./auth";
import { disposable } from "./access";
import {
    open,
    authenticate,
    bounded,
    hash,
    input,
    ip,
    nameField,
    newId,
    quota,
    requireThat,
    seconds,
    sql,
    type Ctx,
} from "./core";
import {
    credential,
    currentDigest,
    establish,
    logAuth,
    ttl,
    welcome,
} from "./sessions";

// All endpoints and accepted authorities are pinned. No URL comes from a token.
const issuer = "https://accounts.google.com";
const keys = createRemoteJWKSet(
    new URL("https://www.googleapis.com/oauth2/v3/certs"),
    {
        timeoutDuration: 5000,
        cooldownDuration: 30000,
        cacheMaxAge: 600000,
    },
);
const browserCookie = "__Host-demlx-google";
const flags = {
    path: "/",
    httpOnly: true,
    secure: true,
    sameSite: "Lax",
} as const;
const random = () =>
    base64url.encode(crypto.getRandomValues(new Uint8Array(32)));
const client = z.object({
    GOOGLE_CLIENT_ID: z
        .string()
        .regex(/^[a-zA-Z0-9_-]+\.apps\.googleusercontent\.com$/),
    GOOGLE_CLIENT_SECRET: z.string().min(12),
});
const begin = z.discriminatedUnion("intent", [
    z.strictObject({ intent: z.literal("login") }),
    z.strictObject({ intent: z.literal("link") }),
    z.strictObject({
        intent: z.literal("register"),
        acceptTerms: z.literal(true),
        turnstileToken: tokenField,
    }),
]);
type Flow = {
    intent: "login" | "register" | "link";
    nonce_hash: string;
    session_hash: string | null;
};
const claims = z.object({
    sub: z
        .string()
        .min(1)
        .max(255)
        .regex(/^[!-~]+$/),
    email: address,
    email_verified: z.literal(true),
    name: z.string().optional(),
    nonce: z.string().min(1),
    hd: z.string().min(1).optional(),
    azp: z.string().optional(),
});
function configuration(c: Ctx) {
    const config = client.safeParse(c.env);
    return config.success &&
        apiOrigin(c) &&
        new URL(c.req.url).origin === apiOrigin(c)
        ? config.data
        : null;
}
const redirectUri = (c: Ctx) => apiOrigin(c) + "/api/v1/auth/google/callback";
open.get("/auth/methods", (c) =>
    c.json({
        email: !!(canSend(c) && c.env.TURNSTILE_SECRET_KEY),
        password: !!c.env.TURNSTILE_SECRET_KEY,
        google: !!configuration(c),
    }),
);
open.post("/auth/google/start", async (c) => {
    const body = await input(c, begin);
    const cfg = configuration(c);
    requireThat(cfg, 503, "google_unavailable");
    await quota(c, "oauth:" + ip(c), 20, 600);
    if (body.intent === "register")
        await human(c, body.turnstileToken, "register");
    const old = await currentDigest(c);
    if (body.intent === "link") {
        await authenticate(c);
        const u = c.get("user");
        requireThat(u.role === "student", 403, "forbidden");
        requireThat(
            seconds() - u.created < 300 &&
                (await sql(
                    c.env.DB,
                    "SELECT 1 FROM sessions WHERE digest=? AND method='email'",
                    old,
                ).first()),
            403,
            "reauthenticate",
        );
    }
    const state = random(),
        nonce = random(),
        verifier = random();
    const challenge = base64url.encode(
        new Uint8Array(
            await crypto.subtle.digest(
                "SHA-256",
                new TextEncoder().encode(verifier),
            ),
        ),
    );
    await sql(
        c.env.DB,
        "INSERT INTO oauth_flows(state_hash,browser_hash,nonce_hash,intent,session_hash,expires) VALUES(?,?,?,?,?,unixepoch()+300)",
        await hash(state),
        await hash(verifier),
        await hash(nonce),
        body.intent,
        old,
    ).run();
    setCookie(c, browserCookie, verifier, { ...flags, maxAge: 300 });
    const url = new URL(issuer + "/o/oauth2/v2/auth");
    url.search = new URLSearchParams({
        response_type: "code",
        client_id: cfg.GOOGLE_CLIENT_ID,
        redirect_uri: redirectUri(c),
        scope: "openid email profile",
        state,
        nonce,
        code_challenge: challenge,
        code_challenge_method: "S256",
        prompt: "select_account",
    }).toString();
    return c.json({ authorizationUrl: url.href });
});

async function exchange(
    c: Ctx,
    cfg: z.infer<typeof client>,
    code: string,
    verifier: string,
    flow: Flow,
) {
    const r = await fetch("https://oauth2.googleapis.com/token", {
        method: "POST",
        redirect: "manual",
        signal: AbortSignal.timeout(8000),
        headers: { "content-type": "application/x-www-form-urlencoded" },
        body: new URLSearchParams({
            grant_type: "authorization_code",
            code,
            client_id: cfg.GOOGLE_CLIENT_ID,
            client_secret: cfg.GOOGLE_CLIENT_SECRET,
            code_verifier: verifier,
            redirect_uri: redirectUri(c),
        }),
    });
    if (!r.ok) {
        await r.body?.cancel();
        throw new Error("exchange");
    }
    const { id_token } = z
        .object({ id_token: z.string().max(16384) })
        .parse(JSON.parse(await bounded(r.body, 32768)));
    const { payload } = await jwtVerify(id_token, keys, {
        algorithms: ["RS256"],
        issuer: [issuer, "accounts.google.com"],
        audience: cfg.GOOGLE_CLIENT_ID,
        requiredClaims: [
            "sub",
            "iat",
            "exp",
            "nonce",
            "email",
            "email_verified",
        ],
        maxTokenAge: "10m",
    });
    const info = claims.parse(payload);
    requireThat(
        payload.aud === cfg.GOOGLE_CLIENT_ID &&
            (!info.azp || info.azp === cfg.GOOGLE_CLIENT_ID) &&
            (await hash(info.nonce)) === flow.nonce_hash,
        401,
        "invalid_identity",
    );
    return info;
}
async function connect(c: Ctx, info: z.infer<typeof claims>, flow: Flow) {
    const db = c.env.DB,
        uid = newId(),
        raw = credential(),
        digest = await hash(raw);
    const ops: D1PreparedStatement[] = [];
    // A Google account using third-party mail can prove control of its
    // subject, but cannot establish present mailbox ownership on its own.
    if (
        flow.intent === "register" &&
        !disposable(info.email) &&
        (info.email.endsWith("@gmail.com") || info.hd)
    ) {
        const name = nameField.safeParse(info.name);
        ops.push(
            sql(
                db,
                `INSERT INTO users(id,email,name,handle,email_login,verified_at)
             SELECT ?,?,?,?,0,unixepoch() WHERE NOT EXISTS(SELECT 1 FROM google_identities WHERE subject=?)
             ON CONFLICT(email) DO NOTHING`,
                uid,
                info.email,
                name.success ? name.data : "DEMLX Learner",
                "learner-" + uid.slice(0, 12),
                info.sub,
            ),
            sql(
                db,
                "INSERT INTO google_identities(subject,uid) SELECT ?,id FROM users WHERE id=?",
                info.sub,
                uid,
            ),
            welcome(db, uid),
        );
    }
    if (flow.intent === "link") {
        // Check the exact, recent mailbox session again inside the write.
        // The Strict session cookie need not travel on Google's cross-site GET.
        ops.push(
            sql(
                db,
                `INSERT INTO google_identities(subject,uid)
          SELECT ?,u.id FROM users u JOIN sessions s ON u.id=s.uid
          WHERE s.digest=? AND s.expires>unixepoch() AND s.created>unixepoch()-300 AND s.method='email'
          AND u.email=? AND u.role='student' AND u.disabled=0 AND u.email_login=1
          ON CONFLICT DO NOTHING`,
                info.sub,
                flow.session_hash,
                info.email,
            ),
        );
    }
    const link = flow.intent === "link";
    ops.push(
        sql(
            db,
            `INSERT INTO sessions(digest,uid,expires,method)
       SELECT ?,u.id,unixepoch()+?,'google' FROM google_identities g JOIN users u ON u.id=g.uid
       WHERE g.subject=? AND u.disabled=0 AND u.role='student' AND u.email=?
       AND (?=0 OR EXISTS(SELECT 1 FROM sessions s WHERE s.uid=u.id AND s.digest=? AND s.method='email' AND s.created>unixepoch()-300 AND s.expires>unixepoch()))`,
            digest,
            ttl,
            info.sub,
            info.email,
            +link,
            flow.session_hash,
        ),
    );
    const user = await establish(c, ops, raw, digest, flow.session_hash);
    return user
        ? link
            ? "linked"
            : "signed_in"
        : link
          ? "link_conflict"
          : "registration_or_link_required";
}
open.get("/auth/google/callback", async (c) => {
    const done = (status: string) => {
        // Only server-defined destinations. Never follow caller-provided URLs.
        if (status === "signed_in" || status === "linked")
            return c.redirect(siteLocation(c, "/path"), 303);
        const notice =
            status === "google_cancelled"
                ? "cancelled"
                : status === "google_unavailable"
                  ? "unavailable"
                  : status === "link_conflict" ||
                      status === "registration_or_link_required"
                    ? "conflict"
                    : "failed";
        return c.redirect(siteLocation(c, "/login?google=" + notice), 303);
    };
    const denied = async (reason: string) => {
        await logAuth(c, reason, "google").run();
        return done(reason);
    };
    const cfg = configuration(c);
    if (!cfg) return done("google_unavailable");
    await quota(c, "callback:" + ip(c), 40, 600);
    const p = new URL(c.req.url).searchParams;
    const state = p.get("state"),
        verifier = getCookie(c, browserCookie);
    const valid = /^[a-zA-Z0-9_-]{43}$/;
    if (
        !state ||
        !valid.test(state) ||
        p.getAll("state").length !== 1 ||
        !verifier ||
        !valid.test(verifier)
    )
        return denied("invalid_state");
    const flow = await sql(
        c.env.DB,
        "DELETE FROM oauth_flows WHERE state_hash=? AND browser_hash=? AND expires>unixepoch() RETURNING intent,nonce_hash,session_hash",
        await hash(state),
        await hash(verifier),
    ).first<Flow>();
    if (!flow) return denied("invalid_state");
    setCookie(c, browserCookie, "", { ...flags, maxAge: 0 });
    if (p.has("error")) return denied("google_cancelled");
    const code = p.get("code");
    if (
        !code ||
        code.length > 2048 ||
        p.getAll("code").length !== 1 ||
        p.getAll("iss").length > 1 ||
        (p.has("iss") && p.get("iss") !== issuer)
    )
        return denied("google_failed");
    let identity;
    try {
        identity = await exchange(c, cfg, code, verifier, flow);
    } catch {
        return denied("google_failed");
    }
    const status = await connect(c, identity, flow);
    return status === "linked" || status === "signed_in"
        ? done(status)
        : denied(status);
});
