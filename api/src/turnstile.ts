import { production, apex } from "./domain";
import { z } from "zod";
import { bounded, Problem, requireThat, type Ctx } from "./core";

const verdict = z.object({
    success: z.boolean(),
    challenge_ts: z.iso.datetime({ offset: true }).optional(),
    hostname: z.string().optional(),
    action: z.string().optional(),
    "error-codes": z.array(z.string()).default([]),
});

export async function verifyTurnstile(
    c: Ctx,
    token: string,
    action: "contact" | "register" | "email_code" | "login" | "password_reset",
) {
    const unavailable =
        action === "contact"
            ? "contact_unavailable"
            : "verification_unavailable";
    const secret = c.env.TURNSTILE_SECRET_KEY;
    requireThat(secret, 503, unavailable);
    let result: z.output<typeof verdict>;
    try {
        const response = await fetch(
            "https://challenges.cloudflare.com/turnstile/v0/siteverify",
            {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    secret,
                    response: token,
                    remoteip: c.req.header("CF-Connecting-IP"),
                }),
                redirect: "manual",
                signal: AbortSignal.timeout(5000),
            },
        );
        if (!response.ok) {
            await response.body?.cancel();
            throw new Error("siteverify");
        }
        result = verdict.parse(JSON.parse(await bounded(response.body, 8192)));
    } catch {
        // Never include upstream responses, tokens or secrets in errors or logs.
        throw new Problem(503, unavailable);
    }

    const errors = result["error-codes"];
    if (!result.success || errors.length) {
        if (errors.includes("timeout-or-duplicate"))
            throw new Problem(400, "turnstile_expired");
        if (
            errors.some((code) =>
                ["missing-input-response", "invalid-input-response"].includes(
                    code,
                ),
            )
        )
            throw new Problem(400, "turnstile_failed");
        throw new Problem(503, unavailable);
    }
    requireThat(
        result.hostname ===
            new URL(production(c) ? apex : c.req.url).hostname &&
            result.action === action &&
            result.challenge_ts,
        400,
        "turnstile_failed",
    );
    const age = Date.now() - Date.parse(result.challenge_ts);
    requireThat(age >= -5000, 400, "turnstile_failed");
    requireThat(age < 300000, 400, "turnstile_expired");
}
