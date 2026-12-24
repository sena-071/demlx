import { z } from "zod";
import {
    type Ctx,
    input,
    ip,
    mac,
    nameField,
    open,
    Problem,
    quota,
    requireThat,
    sql,
} from "./core";
import { verifyTurnstile } from "./turnstile";

const contact = z.strictObject({
    name: nameField,
    email: z.string().trim().toLowerCase().pipe(z.email().max(254)),
    message: z
        .string()
        .trim()
        .min(10)
        .max(2000)
        .regex(/^[^\x00-\x08\x0b\x0c\x0e-\x1f\x7f]*$/),
    turnstileToken: z
        .string()
        .min(1)
        .max(2048)
        .regex(/^[!-~]+$/),
});

// Siteverify redemptions can take time to propagate. An atomic D1 claim
// also covers two successful responses for a single concurrent submission.
// The existing hourly quota sweep removes expired HMACs.
async function claim(c: Ctx, value: string, ttl: number) {
    const row = await sql(
        c.env.DB,
        "INSERT INTO quotas(bucket,n,expires) VALUES(?,1,unixepoch()+?) " +
            "ON CONFLICT(bucket) DO UPDATE SET expires=excluded.expires " +
            "WHERE quotas.expires<=unixepoch()",
        await mac(c.env, value),
        ttl,
    ).run();
    return row.meta.changes === 1;
}

open.post("/contact", async (c) => {
    const { name, email, message, turnstileToken } = await input(c, contact);
    await quota(c, "contact-attempt:" + ip(c), 12, 60);
    await verifyTurnstile(c, turnstileToken, "contact");
    requireThat(
        await claim(c, "turnstile:" + turnstileToken, 360),
        400,
        "turnstile_expired",
    );

    const from = c.env.MAIL_FROM,
        to = c.env.CONTACT_TO;
    requireThat(from && to && c.env.EMAIL, 503, "contact_unavailable");

    const fingerprint = JSON.stringify([
        email,
        message.normalize("NFKC").replace(/\s+/gu, " ").toLowerCase(),
    ]);
    // Reserve before sending. A timeout may occur after mail was accepted.
    // Keep the claim in that case rather than risk sending twice.
    if (!(await claim(c, "contact-body:" + fingerprint, 600))) {
        c.header("Retry-After", "600");
        throw new Problem(429, "rate_limited");
    }
    await quota(c, "contact-ip:" + ip(c), 5, 600);
    await quota(c, "contact-sender:" + email, 3, 900);
    await quota(c, "contact-global", 100, 3600);
    try {
        const receipt = await c.env.EMAIL.send({
            from,
            to,
            replyTo: email,
            subject: "DEMLX contact form",
            text:
                "Name: " +
                name +
                "\nEmail (unverified): " +
                email +
                "\n\n" +
                message,
        });
        if (!receipt?.messageId) throw new Error("missing provider receipt");
    } catch {
        throw new Problem(503, "contact_unavailable");
    }
    return c.json({ status: "accepted" }, 202);
});
