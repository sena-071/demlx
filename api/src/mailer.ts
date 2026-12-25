import { bounded, quota, sql, type Ctx } from "./core";

type Letter = { to: string; subject: string; text: string; replyTo?: string };
function resendKey(c: Ctx) {
    return (c.env as Env & { RESEND_API_KEY?: string }).RESEND_API_KEY;
}
export function canSend(c: Ctx) {
    return !!(
        c.env.MAIL_FROM &&
        (resendKey(c) ? c.env.MAIL_FROM === "noreply@demlx.tech" : c.env.EMAIL)
    );
}

// A receipt means the provider accepted the request. Never log message bodies,
// provider responses or keys. Never retry through another provider.
export async function sendLetter(c: Ctx, letter: Letter) {
    const from = c.env.MAIL_FROM;
    if (!canSend(c) || !from) throw Error("mail unavailable");
    const key = resendKey(c);
    if (!key) {
        const receipt = await c.env.EMAIL.send({ from, ...letter });
        if (!receipt?.messageId) throw Error("missing receipt");
        return;
    }
    // Only a dedicated Free account. Hard ceilings count failures too.
    await quota(c, "outbound-day", 85, 86400);
    const now = new Date();
    const reserved = await sql(
        c.env.DB,
        "INSERT INTO quotas(bucket,n,expires) VALUES(?,1,unixepoch()+2764800) ON CONFLICT(bucket) DO UPDATE SET n=n+1 WHERE n<2600",
        "outbound-month:" + now.toISOString().slice(0, 7),
    ).run();
    if (!reserved.meta.changes) throw Error("mail unavailable");
    const response = await fetch("https://api.resend.com/emails", {
        method: "POST",
        redirect: "manual",
        signal: AbortSignal.timeout(8000),
        headers: {
            "Content-Type": "application/json",
            Authorization: "Bearer " + key,
        },
        body: JSON.stringify({
            from,
            to: [letter.to],
            subject: letter.subject,
            text: letter.text,
            reply_to: letter.replyTo,
        }),
    });
    if (!response.ok) {
        await response.body?.cancel();
        throw Error("mail unavailable");
    }
    const receipt = JSON.parse(await bounded(response.body, 2048));
    if (typeof receipt?.id !== "string" || !receipt.id)
        throw Error("missing receipt");
}
