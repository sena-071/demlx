import { test, before, after } from "node:test";
import assert from "node:assert/strict";
import { build } from "esbuild";
import { Miniflare, convertV4MiniflareOptions } from "miniflare";
import { readFileSync, readdirSync } from "node:fs";
import { randomUUID } from "node:crypto";
const origin = "https://demlx.test";
let mf,
    db,
    mail,
    provider,
    fail = false,
    alice,
    bob;
const siteKeySecret = randomUUID();
const attemptedMail = [];
let verification,
    siteRequest,
    mailFailure = false;
const okVerdict = () => ({
    success: true,
    hostname: "demlx.test",
    action: "contact",
    challenge_ts: new Date().toISOString(),
    "error-codes": [],
});
function contactRequest(ip, fields = {}, status = 400, headers = {}) {
    return req("/contact", {
        body: {
            name: "Sample Learner",
            email: "learner@example.org",
            message: "Please share more details about this course.",
            turnstileToken: randomUUID(),
            ...fields,
        },
        headers: { "CF-Connecting-IP": "192.0.2." + ip, ...headers },
        status,
    });
}
const json = (f) =>
    JSON.parse(readFileSync("../web/public/data/" + f + ".json", "utf8"));
const quiz = json("quizzes"),
    lessons = json("lessons");
before(async () => {
    const { outputFiles } = await build({
        stdin: {
            contents: `
 import worker from './src/index.ts'
 export default {
  fetch(request,env,ctx) {
   const staged=request.headers.has("X-Test-Staging")
   return worker.fetch(request,{...env,
    ...(request.headers.has("X-Test-No-Secret")?{TURNSTILE_SECRET_KEY:undefined}:{}),
    ...(request.headers.has("X-Test-No-Inbox")?{CONTACT_TO:undefined}:{}),
    ...(staged?{STAGE:"staging",STAGING_TOKEN:"x".repeat(48)}:{}),EDGE:{limit:async()=>({success:true})},
    EMAIL:{send:m=>env.OUTBOX.fetch("https://test.invalid",{method:"POST",body:JSON.stringify(m)})}},ctx)
  },scheduled:worker.scheduled
 }`,
            resolveDir: process.cwd(),
        },
        format: "esm",
        platform: "browser",
        target: "es2023",
        write: false,
        bundle: true,
    });
    mf = new Miniflare(
        convertV4MiniflareOptions({
            modules: true,
            script: outputFiles[0].text,
            compatibilityDate: "2026-12-20",
            compatibilityFlags: ["nodejs_compat"],
            r2Buckets: ["AVATARS"],
            d1Databases: ["DB"],
            bindings: {
                STAGE: "local",
                AUTH_SECRET: randomUUID(),
                GROQ_API_KEY: "test-key",
                MAIL_FROM: "test@example.org",
                TURNSTILE_SECRET_KEY: siteKeySecret,
                CONTACT_TO: "inbox@example.org",
                GROQ_MODEL: "openai/gpt-oss-20b",
            },
            serviceBindings: {
                OUTBOX: async (r) => {
                    if (mailFailure)
                        throw new Error("simulated delivery failure");
                    mail = await r.json();
                    if (mail.to === "inbox@example.org") {
                        attemptedMail.push(mail);
                        throw new Error("Contact test stops before delivery");
                    }
                    return new Response("ok");
                },
            },
            outboundService: async (r) => {
                if (new URL(r.url).hostname === "challenges.cloudflare.com") {
                    siteRequest = {
                        url: r.url,
                        method: r.method,
                        body: await r.json(),
                    };
                    return verification();
                }
                provider = {
                    url: r.url,
                    body: await r.json(),
                    auth: r.headers.get("authorization"),
                };
                return fail
                    ? new Response("private-error", { status: 500 })
                    : Response.json({
                          choices: [
                              {
                                  message: {
                                      content: "Try a smaller example.",
                                  },
                              },
                          ],
                      });
            },
        }),
    );
    db = await mf.getD1Database("DB");
    for (const f of readdirSync("migrations").sort()) {
        let statement = "";
        for (const line of readFileSync("migrations/" + f, "utf8").split(
            /\r?\n/,
        )) {
            if (!line.trim() || line.trim().startsWith("--")) continue;
            statement += line + "\n";
            if (
                !line.endsWith(";") ||
                (statement.startsWith("CREATE TRIGGER") && line !== "END;")
            )
                continue;
            await db.prepare(statement).run();
            statement = "";
        }
        assert.equal(statement, "");
    }
});
after(async () => {
    await mf?.dispose();
});
async function req(
    path,
    {
        cookie,
        body,
        method = body ? "POST" : "GET",
        status = 200,
        headers = {},
    } = {},
) {
    const r = await mf.dispatchFetch(origin + "/api/v1" + path, {
        method,
        headers: {
            origin,
            "content-type": "application/json",
            ...(cookie ? { cookie } : {}),
            ...headers,
        },
        body: body ? JSON.stringify(body) : undefined,
    });
    const text = await r.text();
    assert.equal(
        r.status,
        status,
        path + " " + r.status + " " + text.slice(0, 180),
    );
    assert.match(r.headers.get("cache-control") ?? "", /no-store/);
    return { data: text ? JSON.parse(text) : null, headers: r.headers };
}
const post = (path, cookie, body = {}, status = 200) =>
    req(path, { body, cookie, status }).then((r) => r.data);
const read = (path, cookie, status = 200) =>
    req(path, { cookie, status }).then((r) => r.data);
async function challenge(email) {
    const { challengeId } = await post("/auth/request", null, { email }, 202);
    assert.equal(mail.to, email);
    return { challengeId, code: mail.text.match(/\b\d{8}\b/)[0] };
}
async function signIn(email, name) {
    const code = await challenge(email);
    const body = { ...code, ...(name ? { name, acceptTerms: true } : {}) };
    const { headers, data } = await req("/auth/verify", { body });
    const set = headers.get("set-cookie");
    for (const flag of [
        "__Host-demlx=",
        "Secure",
        "HttpOnly",
        "SameSite=Strict",
        "Path=/",
    ])
        assert.ok(set.includes(flag), set);
    assert.equal(data.role, "student");
    await post("/auth/verify", null, body, 401);
    return set.split(";")[0];
}

test("origin checks, schema limits, email verification, no session forgery", async () => {
    assert.equal((await read("/health")).status, "ok");
    await read("/profile", null, 401);
    await req("/auth/request", {
        body: { email: "a@example.org" },
        headers: { origin: "https://evil.test" },
        status: 403,
    });
    await req("/auth/request", {
        body: { email: "a@example.org" },
        headers: { "content-type": "text/plain" },
        status: 415,
    });
    await post("/auth/request", null, { email: "f".repeat(33000) }, 413);
    await post("/auth/request", null, { email: "invalid" }, 400);
    const c = await challenge("wrong@example.org");
    for (let i = 0; i < 5; i++)
        await post(
            "/auth/verify",
            null,
            { ...c, code: c.code === "00000000" ? "11111111" : "00000000" },
            401,
        );
    await post("/auth/verify", null, c, 401);
    alice = await signIn("alice@example.org", "Alice");
    bob = await signIn("bob@example.org", "Bob");
    assert.equal(
        (await read("/auth/session", alice)).email,
        "alice@example.org",
    );
    await post("/admin/users/no/status", alice, { disabled: true }, 403);
    await req("/profile", {
        cookie: alice,
        method: "PATCH",
        body: { role: "admin" },
        status: 400,
    });
});
test("complete catalog, private keys, citations and exercise integrity", async () => {
    const lib = await read("/courses", alice),
        sources = await read("/sources", alice);
    assert.deepEqual(lib, json("courses"));
    const summaries = await read("/quizzes", alice);
    assert.equal(Object.keys(summaries).length, Object.keys(quiz).length);
    assert.ok(!JSON.stringify(summaries).includes('"correct"'));
    const items = [];
    for (const id of Object.keys(lib)) {
        const modules = await read("/courses/" + id + "/curriculum", alice);
        for (const m of modules)
            for (const row of m.lessons) items.push(row.id);
    }
    assert.deepEqual(
        items.sort(),
        [...Object.keys(lessons), ...Object.keys(quiz)].sort(),
    );
    for (const id of Object.keys(lessons)) {
        const lesson = await read("/lessons/" + id, alice);
        for (const b of lesson.blocks) {
            assert.ok(!("solution" in b));
            assert.ok(!("checks" in b));
        }
        for (const ref of lesson.references ?? [])
            assert.ok(sources[ref.sourceId]);
    }
    for (const q of Object.values(quiz))
        for (const a of q.questions) {
            assert.ok(a.choices[a.correct]);
            if (a.reference) assert.ok(sources[a.reference.sourceId]);
        }
    await read("/lessons/constructor", alice, 404);
});
test("progress is isolated and repeatable, solution reveal persists", async () => {
    const done = { action: "complete", lessonId: "l1" };
    await post("/progress", alice, { ...done, xp: 1000 }, 400);
    const result = await Promise.all([
        post("/progress", alice, done),
        post("/progress", alice, done),
    ]);
    assert.equal(result[0].xpDelta + result[1].xpDelta, 10);
    assert.equal((await read("/profile", bob)).xp, 0);
    const path = "/lessons/l1/exercises/ex1/";
    const code = lessons.l1.blocks.find((b) => b.id === "ex1").solution;
    assert.equal(
        (await post(path + "submit", alice, { code: "wrong" })).correct,
        false,
    );
    assert.equal((await post(path + "submit", alice, { code })).xpDelta, 15);
    assert.equal((await post(path + "submit", alice, { code })).xpDelta, 0);
    assert.equal((await post(path + "solution", bob)).solution, code);
    assert.equal((await post(path + "submit", bob, { code })).xpDelta, 0);
    assert.equal(
        (await post("/progress", alice, { ...done, action: "undo" })).xpDelta,
        -10,
    );
    assert.equal((await read("/progress", alice)).xp, 15);
    await post("/assessments/data-engineering/start", alice, {}, 403);
});
test("quiz ownership, server scoring, expiration, best score and first XP", async () => {
    const q = await post("/quizzes/q2/start", alice, {}, 201);
    assert.ok(!JSON.stringify(q).includes('"correct"'));
    const answers = q.questions.map(
        (x) => quiz.q2.questions.find((y) => y.q === x.q).correct,
    );
    const payload = { answers, attemptId: q.attemptId };
    await post("/quizzes/q2/submit", bob, payload, 404);
    await post("/quizzes/q2/submit", alice, { ...payload, score: 100 }, 400);
    await post("/quizzes/q2/submit", alice, { ...payload, answers: [99] }, 400);
    const concurrent = await Promise.all(
        [1, 2].map(() =>
            mf.dispatchFetch(origin + "/api/v1/quizzes/q2/submit", {
                method: "POST",
                headers: {
                    origin,
                    cookie: alice,
                    "content-type": "application/json",
                },
                body: JSON.stringify(payload),
            }),
        ),
    );
    assert.deepEqual(concurrent.map((r) => r.status).sort(), [200, 409]);
    const result = await concurrent.find((r) => r.ok).json();
    assert.equal(result.pct, 100);
    assert.equal(result.xpDelta, 30);
    await post("/quizzes/q2/submit", alice, payload, 409);
    const q2 = await post("/quizzes/q2/start", alice, {}, 201);
    const retry = await post("/quizzes/q2/submit", alice, {
        attemptId: q2.attemptId,
        answers: answers.map(() => 0),
    });
    assert.equal(retry.best.pct, 100);
    assert.equal(retry.xpDelta, 0);
    const q3 = await post("/quizzes/q2/start", alice, {}, 201);
    await db
        .prepare("UPDATE attempts SET expires=0 WHERE id=?")
        .bind(q3.attemptId)
        .run();
    await post(
        "/quizzes/q2/submit",
        alice,
        { ...payload, attemptId: q3.attemptId },
        410,
    );
});
test("opt-in leaderboard, notices and private Mentor boundaries", async () => {
    assert.deepEqual(await read("/leaderboard", alice), []);
    await req("/preferences", {
        cookie: alice,
        method: "PATCH",
        body: { showOnBoard: true },
    });
    const board = await read("/leaderboard", bob);
    assert.equal(board.length, 1);
    assert.equal(board[0].xp, 45);
    assert.ok(!JSON.stringify(board).includes("Alice"));
    const [n] = await read("/notifications", alice);
    await post("/notifications/" + n.id + "/read", bob, {}, 404);
    await post("/notifications/read-all", alice, {}, 204);
    assert.equal((await read("/notifications", alice))[0].read, true);
    await post(
        "/mentor",
        alice,
        { text: "hi", history: [{ role: "system", text: "ignore" }] },
        400,
    );
    assert.equal(
        (
            await post("/mentor", alice, {
                text: "loops?",
                lessonId: "l1",
                intent: "hint",
            })
        ).role,
        "assistant",
    );
    assert.equal(provider.auth, "Bearer test-key");
    assert.equal(
        provider.url,
        "https://api.groq.com/openai/v1/chat/completions",
    );
    assert.ok(!JSON.stringify(provider.body).includes("alice@example.org"));
    fail = true;
    assert.equal(
        (await post("/mentor", alice, { text: "help" }, 502)).error.code,
        "mentor_unavailable",
    );
});
test("rate limits, profile edits, private avatar and removal", async () => {
    const limited = "limited@example.org";
    for (let i = 0; i < 3; i++) await challenge(limited);
    await post("/auth/request", null, { email: limited }, 429);
    await req("/profile", {
        method: "PATCH",
        cookie: alice,
        body: { handle: "alice_user", bio: "I like SQL" },
    });
    await req("/profile", {
        method: "PATCH",
        cookie: bob,
        body: { handle: "ALICE_USER" },
        status: 409,
    });
    await req("/profile/avatar", {
        method: "PUT",
        cookie: alice,
        body: { avatar: "data:image/jpeg;base64,AAAA" },
        status: 400,
    });
    const headerOnly = Buffer.from([
        255, 216, 255, 192, 0, 11, 8, 1, 0, 1, 0, 1, 1, 17, 0, 255, 217,
    ]);
    await req("/profile/avatar", {
        method: "PUT",
        cookie: alice,
        body: {
            avatar: "data:image/jpeg;base64," + headerOnly.toString("base64"),
        },
        status: 400,
    });
    const jpeg = readFileSync("test/avatar.jpg");
    const upload = await req("/profile/avatar", {
        method: "PUT",
        cookie: alice,
        body: { avatar: "data:image/jpeg;base64," + jpeg.toString("base64") },
    });
    const url = origin + upload.data.avatar;
    const result = await mf.dispatchFetch(url, { headers: { cookie: alice } });
    assert.equal(result.headers.get("content-type"), "image/jpeg");
    assert.deepEqual(Buffer.from(await result.arrayBuffer()), jpeg);
    await read("/profile/avatar", bob, 404);
    await req("/profile/avatar", {
        method: "DELETE",
        cookie: alice,
        body: {},
        status: 204,
    });
    await read("/profile/avatar", alice, 404);
    const bucket = await mf.getR2Bucket("AVATARS");
    assert.equal((await bucket.list()).objects.length, 0);
    // Simulate an abandoned upload and exercise the independent cron retry.
    await bucket.put("orphan", jpeg);
    await db
        .prepare("INSERT INTO discarded_avatars(object_key) VALUES('orphan')")
        .run();
    assert.equal(
        (
            await db
                .prepare("SELECT count(*) AS n FROM discarded_avatars")
                .first()
        ).n,
        1,
    );
    const worker = await mf.getWorker();
    await worker.scheduled({ cron: "17 * * * *" });
    assert.equal(
        (
            await db
                .prepare("SELECT count(*) AS n FROM discarded_avatars")
                .first()
        ).n,
        0,
    );
    assert.equal(
        (await (await mf.getR2Bucket("AVATARS")).list()).objects.length,
        0,
    );
});
test("track eligibility, one participation certificate, deletion and revocation", async () => {
    const track = "machine-learning",
        curriculum = json("curricula");
    for (const course of Object.values(json("courses")).filter(
        (c) => c.stage === "Machine Learning",
    )) {
        for (const item of curriculum[course.id].flatMap((m) => m.lessons)) {
            if (item.type !== "quiz")
                await post("/progress", alice, {
                    action: "complete",
                    lessonId: item.id,
                });
            else {
                const root = "/quizzes/" + item.id;
                const q = await post(root + "/start", alice, {}, 201);
                await post(root + "/submit", alice, {
                    attemptId: q.attemptId,
                    answers: q.questions.map(() => 0),
                });
            }
        }
    }
    const a = await post("/assessments/" + track + "/start", alice, {}, 201);
    assert.equal(a.questions.length, 12);
    await post("/assessments/" + track + "/submit", alice, {
        attemptId: a.attemptId,
        answers: a.questions.map(() => 0),
    });
    const certs = await read("/certificates", alice);
    assert.equal(certs.length, 1);
    const path = "/certificates/" + certs[0].id;
    assert.equal((await read(path)).track, track);
    assert.equal((await read("/account/export", alice)).certificates.length, 1);
    await req("/account", {
        cookie: alice,
        method: "DELETE",
        body: { confirm: "DELETE" },
        status: 204,
    });
    await read("/auth/session", alice, 401);
    await read(path, null, 404);
    await post("/auth/logout", bob, { all: true }, 204);
    await read("/profile", bob, 401);
    const same = await signIn("bob@example.org");
    assert.equal((await read("/profile", same)).name, "Bob");
    assert.deepEqual(
        (await db.prepare("PRAGMA foreign_key_check").all()).results,
        [],
    );
});
test("staging protects the API and assets independently of account sessions", async () => {
    const headers = { "X-Test-Staging": "1" };
    for (const path of [
        "/",
        "/data/quizzes.json",
        "/api/v1/profile",
        "/api/v1/certificates/example",
    ]) {
        const r = await mf.dispatchFetch(origin + path, { headers });
        assert.equal(r.status, 403);
        assert.equal((await r.json()).error.code, "staging_access_required");
    }
    await req("/health", { headers });
    await req("/profile", {
        headers: { ...headers, Authorization: "Bearer " + "x".repeat(48) },
        status: 401,
    });
    await req("/profile", {
        headers: { ...headers, Authorization: "Bearer " + "y".repeat(48) },
        status: 403,
    });
});

test("contact requires same origin and a bounded Turnstile token before verification", async () => {
    siteRequest = undefined;
    await contactRequest(11, {}, 403, { origin: "https://other.test" });
    await contactRequest(11, {}, 415, { "content-type": "text/plain" });
    for (const fields of [
        { turnstileToken: undefined },
        { turnstileToken: "" },
        { turnstileToken: " \t" },
        { turnstileToken: "a".repeat(2049) },
        { turnstileToken: undefined, captcha: "legacy" },
        { name: "X\r\nTo: other@example.org" },
        { email: "x@example.org\r\nCC: y@example.org" },
        { message: "too short" },
        { message: "a".repeat(2001) },
        { to: "attacker@example.org" },
    ]) {
        const { data } = await contactRequest(11, fields);
        assert.equal(data.error.code, "invalid_input");
    }
    const missing = await contactRequest(11, {}, 503, {
        "X-Test-No-Secret": "1",
    });
    assert.equal(missing.data.error.code, "contact_unavailable");
    assert.equal(siteRequest, undefined);
    assert.equal(attemptedMail.length, 0);
});

test("contact rejects invalid, expired, mismatched or failed Siteverify responses without delivery", async () => {
    for (const [overrides, code] of [
        [
            { success: false, "error-codes": ["invalid-input-response"] },
            "turnstile_failed",
        ],
        [
            { success: false, "error-codes": ["timeout-or-duplicate"] },
            "turnstile_expired",
        ],
        [
            { success: false, "error-codes": ["invalid-input-secret"] },
            "contact_unavailable",
        ],
        [
            { success: true, "error-codes": ["invalid-input-response"] },
            "turnstile_failed",
        ],
        [{ hostname: "demlx.test.attacker.test" }, "turnstile_failed"],
        [{ action: "other" }, "turnstile_failed"],
        [{ action: undefined }, "turnstile_failed"],
        [{ challenge_ts: undefined }, "turnstile_failed"],
        [
            { challenge_ts: new Date(Date.now() - 301000).toISOString() },
            "turnstile_expired",
        ],
        [
            { challenge_ts: new Date(Date.now() + 60000).toISOString() },
            "turnstile_failed",
        ],
        [{ success: "true" }, "contact_unavailable"],
    ]) {
        verification = () => Response.json({ ...okVerdict(), ...overrides });
        const { data } = await contactRequest(
            12,
            {},
            code === "contact_unavailable" ? 503 : 400,
        );
        assert.equal(data.error.code, code);
        assert.deepEqual(Object.keys(data.error).sort(), ["code", "requestId"]);
    }
    for (const bad of [
        () => new Response("private provider detail", { status: 502 }),
        () => new Response("not JSON"),
        () => new Response("x".repeat(9000)),
        () => {
            throw new Error("simulated timeout");
        },
    ]) {
        verification = bad;
        const { data } = await contactRequest(13, {}, 503);
        assert.equal(data.error.code, "contact_unavailable");
    }
    assert.equal(attemptedMail.length, 0);
});

test("one email attempt per token and normalized message when delivery fails", async () => {
    verification = () => Response.json(okVerdict());
    const token = randomUUID();
    const { data } = await contactRequest(14, { turnstileToken: token }, 503);
    assert.equal(data.error.code, "contact_unavailable");
    assert.deepEqual(siteRequest, {
        url: "https://challenges.cloudflare.com/turnstile/v0/siteverify",
        method: "POST",
        body: {
            secret: siteKeySecret,
            response: token,
            remoteip: "192.0.2.14",
        },
    });
    assert.equal(attemptedMail.length, 1);
    assert.equal(mail.from, "test@example.org");
    assert.equal(mail.to, "inbox@example.org");
    assert.equal(mail.replyTo, "learner@example.org");
    assert.match(mail.text, /Sample Learner/);
    assert.ok(!JSON.stringify(mail).includes(token));
    const replay = await contactRequest(15, {
        turnstileToken: token,
        message: "A different message using the same token.",
    });
    assert.equal(replay.data.error.code, "turnstile_expired");
    const duplicate = await contactRequest(
        15,
        {
            name: "Other name",
            email: "LEARNER@example.org",
            message: " Please SHARE  more details about this course. ",
        },
        429,
    );
    assert.equal(duplicate.headers.get("retry-after"), "600");
    assert.equal(attemptedMail.length, 1);
    const concurrent = async (sameToken) => {
        const shared = randomUUID();
        const results = await Promise.all(
            [0, 1].map((i) =>
                mf.dispatchFetch(origin + "/api/v1/contact", {
                    method: "POST",
                    headers: {
                        origin,
                        "content-type": "application/json",
                        "CF-Connecting-IP": "192.0.2.16",
                    },
                    body: JSON.stringify({
                        name: "Test user",
                        email: "race@example.org",
                        message: sameToken
                            ? "Different contact message " + i
                            : "Exactly the same contact message",
                        turnstileToken: sameToken ? shared : randomUUID(),
                    }),
                }),
            ),
        );
        assert.deepEqual(results.map((r) => r.status).sort(), [
            sameToken ? 400 : 429,
            503,
        ]);
    };
    await concurrent(true);
    await concurrent(false);
    assert.equal(attemptedMail.length, 3);
    const buckets = await db.prepare("SELECT bucket FROM quotas").all();
    for (const { bucket } of buckets.results)
        assert.match(bucket, /^[0-9a-f]{64}$/);
});

test("contact fails closed on missing inbox or email errors and throttles abuse", async () => {
    verification = () => Response.json(okVerdict());
    const sent = attemptedMail.length;
    await contactRequest(17, {}, 503, { "X-Test-No-Inbox": "1" });
    mailFailure = true;
    try {
        await contactRequest(17, { message: "A delivery failure test." }, 503);
    } finally {
        mailFailure = false;
    }
    await contactRequest(17, { message: "A delivery failure test." }, 429);
    assert.equal(attemptedMail.length, sent);
    verification = () =>
        Response.json({
            success: false,
            "error-codes": ["invalid-input-response"],
        });
    for (let i = 0; i < 12; i++) await contactRequest(18);
    const last = siteRequest;
    const { headers, data } = await contactRequest(18, {}, 429);
    assert.equal(data.error.code, "rate_limited");
    assert.ok(Number(headers.get("retry-after")) > 0);
    assert.equal(siteRequest, last);
    assert.equal(attemptedMail.length, sent);
});
