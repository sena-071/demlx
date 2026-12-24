// Contact route regression check for staging Pages. Never send a valid
// challenge, any test credential or a learner cookie to this public origin.
import assert from "node:assert/strict";
import { randomUUID } from "node:crypto";
const base = "https://frontend.demlx-frontend-preview.pages.dev";
const ref = process.argv[2];
if (ref) assert.match(ref, /^[a-f0-9]{8}$/);
const sites = [base];
if (ref) sites.push(base.replace("frontend.", ref + "."));
for (const origin of sites) {
    const invalid = {
        name: "Gateway QA",
        email: "qa@example.invalid",
        message: "Invalid token test",
        turnstileToken: randomUUID(),
    };
    const cases = [
        ["contact", {}, 400, "invalid_input"],
        ["contact", invalid, 400, "turnstile_failed"],
        ["contact", {}, 403, "invalid_origin", "https://invalid.example"],
        ["profile", {}, 404, "not_found"],
        ["contact", null, 204],
    ];
    for (const [path, body, status, error, from] of cases) {
        const response = await fetch(origin + "/api/v1/" + path, {
            method: body ? "POST" : "OPTIONS",
            headers: {
                "Content-Type": "application/json",
                Origin: from ?? origin,
            },
            body: body ? JSON.stringify(body) : undefined,
            redirect: "error",
            signal: AbortSignal.timeout(15000),
        });
        assert.equal(
            response.status,
            status,
            origin +
                " " +
                path +
                " expected " +
                status +
                " got " +
                response.status,
        );
        if (error) {
            assert.match(
                response.headers.get("content-type") ?? "",
                /application\/json/,
                origin + " " + path + " expected JSON for " + error + " ray " + response.headers.get("cf-ray"),
            );
            assert.equal((await response.json()).error.code, error);
        }
    }
    console.log(
        "PASS",
        origin,
        "contact POST, Siteverify rejection, foreign origin, private routes, OPTIONS",
    );
}
