// Test-only signing key and provider transport. No live Google credentials.
import { SignJWT, generateKeyPair, exportJWK, base64url } from "jose";
import { webcrypto, randomUUID } from "node:crypto";
export const clientID = "fixture.apps.googleusercontent.com";
export const clientSecret = randomUUID();
const { privateKey, publicKey } = await generateKeyPair("RS256");
const alt = await generateKeyPair("RS256");
const key = {
    ...(await exportJWK(publicKey)),
    kid: "fixture",
    alg: "RS256",
    use: "sig",
};
const codes = new Map();
export const calls = [];
export function issueCode(auth, claims = {}, badSignature = false) {
    const code = randomUUID();
    codes.set(code, { auth, claims, badSignature });
    return code;
}
export async function mockGoogle(r) {
    if (r.url === "https://www.googleapis.com/oauth2/v3/certs")
        return Response.json({ keys: [key] });
    if (r.url !== "https://oauth2.googleapis.com/token")
        throw new Error("Unexpected provider");
    const params = new URLSearchParams(await r.text()),
        code = params.get("code"),
        entry = codes.get(code);
    calls.push(code);
    codes.delete(code);
    if (!entry) return new Response(null, { status: 400 });
    const { auth, claims, badSignature } = entry;
    const challenge = base64url.encode(
        new Uint8Array(
            await webcrypto.subtle.digest(
                "SHA-256",
                new TextEncoder().encode(params.get("code_verifier")),
            ),
        ),
    );
    if (
        r.method !== "POST" ||
        params.get("client_id") !== clientID ||
        params.get("client_secret") !== clientSecret ||
        params.get("redirect_uri") !== auth.get("redirect_uri") ||
        params.get("grant_type") !== "authorization_code" ||
        challenge !== auth.get("code_challenge")
    )
        return new Response(null, { status: 400 });
    const now = Math.floor(Date.now() / 1000);
    const token = await new SignJWT({
        iss: "https://accounts.google.com",
        aud: clientID,
        iat: now,
        exp: now + 300,
        nonce: auth.get("nonce"),
        sub: "subject-1",
        email: "learner@gmail.com",
        email_verified: true,
        name: "G Learner",
        ...claims,
    })
        .setProtectedHeader({ alg: "RS256", kid: "fixture" })
        .sign(badSignature ? alt.privateKey : privateKey);
    return Response.json({
        id_token: token,
        access_token: "never-store",
        refresh_token: "never-store",
    });
}
