import { bounded, quota, sql, type Ctx } from "./core";

type Letter = { to: string; subject: string; text: string; replyTo?: string };
const sender = "noreply@demlx.tech";
const inbox = "contact@demlx.tech";
const pauseBucket = "resend:paused";

function resendKey(c: Ctx) {
    return (c.env as Env & { RESEND_API_KEY?: string }).RESEND_API_KEY;
}

function usingResend(c: Ctx) {
    // A missing or rotated key must never cause a staging send via another service.
    return c.env.MAIL_TRANSPORT === "resend" || resendKey(c) !== undefined;
}

export function canSend(c: Ctx) {
    if (usingResend(c)) {
        const key = resendKey(c);
        return c.env.MAIL_FROM === sender && !!key && !/\s/.test(key);
    }
    return !!(c.env.MAIL_FROM && c.env.EMAIL);
}

export function contactRecipient(c: Ctx) {
    const to = c.env.CONTACT_TO;
    return usingResend(c) && to !== inbox ? undefined : to;
}

async function reserve(c: Ctx, contact: boolean) {
    // Shared across isolates. Keep most of the budget available for account mail.
    const db = c.env.DB;
    const paused = await sql(
        db,
        "SELECT 1 FROM quotas WHERE bucket=? AND expires>unixepoch()",
        pauseBucket,
    ).first();
    if (paused) throw Error("mail unavailable");
    if (contact) await quota(c, "outbound-contact", 20, 86400);
    await quota(c, "outbound-day", 85, 86400);
    const reserved = await sql(
        db,
        "INSERT INTO quotas(bucket,n,expires) VALUES(?,1,unixepoch()+2764800) ON CONFLICT(bucket) DO UPDATE SET n=n+1 WHERE n<2600",
        "outbound-month:" + new Date().toISOString().slice(0, 7),
    ).run();
    if (!reserved.meta.changes) throw Error("mail unavailable");
}

async function pause(c: Ctx, response: Response) {
    const seconds = Number(response.headers.get("retry-after"));
    const wait = Number.isSafeInteger(seconds) && seconds > 0 ? seconds : 60;
    await sql(
        c.env.DB,
        "INSERT INTO quotas(bucket,n,expires) VALUES(?,1,unixepoch()+?) ON CONFLICT(bucket) DO UPDATE SET expires=max(quotas.expires,excluded.expires)",
        pauseBucket,
        wait,
    ).run();
}

// A receipt confirms provider acceptance only. Keep mail content, credentials,
// and provider response bodies out of logs, D1, and client responses.
export async function sendLetter(c: Ctx, letter: Letter) {
    const from = c.env.MAIL_FROM;
    if (!canSend(c) || !from) throw Error("mail unavailable");
    if (!usingResend(c)) {
        const receipt = await c.env.EMAIL.send({ from, ...letter });
        if (!receipt?.messageId) throw Error("missing receipt");
        return;
    }
    const key = resendKey(c);
    const contact = letter.replyTo !== undefined;
    if (!key || (contact && letter.to !== contactRecipient(c)))
        throw Error("mail unavailable");
    await reserve(c, contact);
    const response = await fetch("https://api.resend.com/emails", {
        method: "POST",
        redirect: "manual",
        signal: AbortSignal.timeout(8000),
        headers: {
            "Content-Type": "application/json",
            "User-Agent": "DEMLX-Worker/1.0",
            Authorization: "Bearer " + key,
        },
        body: JSON.stringify({
            from: "DEMLX Notifications <" + sender + ">",
            to: [letter.to],
            subject: letter.subject,
            text: letter.text + "\n\nDEMLX Academy",
            reply_to: letter.replyTo,
        }),
    });
    if (!response.ok) {
        await response.body?.cancel();
        if (response.status === 429) await pause(c, response);
        throw Error("mail unavailable");
    }
    const receipt = JSON.parse(await bounded(response.body, 2048));
    if (typeof receipt?.id !== "string" || !receipt.id.trim() || receipt.error)
        throw Error("missing receipt");
}
