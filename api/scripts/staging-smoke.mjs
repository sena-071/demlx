import { randomBytes, randomUUID, createHash } from "node:crypto";
import { execFileSync } from "node:child_process";
import { readFileSync } from "node:fs";
import assert from "node:assert/strict";
const origin = "https://demlx-staging.demlx-api.workers.dev";
const bearer = process.env.DEMLX_TEST_TOKEN;
delete process.env.DEMLX_TEST_TOKEN;
assert.ok(bearer?.length === 64);
const configuration = JSON.parse(readFileSync("wrangler.jsonc", "utf8")).env
    .staging;
assert.equal(configuration.name, "demlx-staging");
assert.equal(
    configuration.d1_databases[0].database_id,
    "73b718ea-7036-42ed-8706-c5a35860deba",
);
// The pinned staging database UUID must belong to the current Wrangler account.
function run(sql) {
    const stdout = execFileSync(
        process.execPath,
        [
            "node_modules/wrangler/bin/wrangler.js",
            "d1",
            "execute",
            "DB",
            "--remote",
            "--env",
            "staging",
            "--json",
            "--command",
            sql,
        ],
        { encoding: "utf8", stdio: ["ignore", "pipe", "pipe"], timeout: 75000 },
    );
    const rows = JSON.parse(stdout);
    assert.ok(rows.length && rows.every((x) => x.success));
    return rows.at(-1).results;
}
const log = (label) => console.log("PASS", label);
const alice = randomUUID(),
    bob = randomUUID(),
    session = () => randomBytes(32).toString("hex"),
    one = session(),
    two = session();
function setup(id, key) {
    const digest = createHash("sha256").update(key).digest("hex");
    return (
        "INSERT INTO users(id,email,name,handle) VALUES ('" +
        id +
        "','" +
        id +
        "@example.invalid','Staging QA','qa-" +
        id.slice(0, 12) +
        "');INSERT INTO sessions(digest,uid,expires) VALUES ('" +
        digest +
        "','" +
        id +
        "',unixepoch()+240);"
    );
}
async function hit(
    path,
    { key = one, method, body, status = 200, gate = true, from = origin } = {},
) {
    const r = await fetch(origin + path, {
        method: method ?? (body ? "POST" : "GET"),
        redirect: "error",
        signal: AbortSignal.timeout(20000),
        headers: {
            origin: from,
            "content-type": "application/json",
            ...(gate ? { authorization: "Bearer " + bearer } : {}),
            ...(key ? { cookie: "__Host-demlx=" + key } : {}),
        },
        body: body === undefined ? undefined : JSON.stringify(body),
    });
    const ct = r.headers.get("content-type") ?? "";
    const result =
        r.status === 204
            ? null
            : ct.includes("application/json")
              ? await r.json()
              : ct.includes("image/jpeg")
                ? Buffer.from(await r.arrayBuffer())
                : await r.text();
    if (![].concat(status).includes(r.status))
        throw Error(
            path +
                " got " +
                r.status +
                " " +
                (result?.error?.code ?? "") +
                " requestId " +
                (r.headers.get("x-request-id") ?? "-") +
                " ray " +
                r.headers.get("cf-ray"),
        );
    if (path.startsWith("/api/"))
        assert.match(r.headers.get("cache-control") || "", /no-store/);
    return result;
}
const api = (url, opts) => hit("/api/v1" + url, opts);
const post = (url, body = {}, status = 200) => api(url, { body, status });
assert.equal((await api("/health", { gate: false, key: null })).status, "ok");
await hit("/", { gate: false, key: null, status: 403 });
await hit("/data/quizzes.json", { gate: false, key: null, status: 403 });
await api("/profile", { gate: false, key: null, status: 403 });
await api("/profile", { key: null, status: 401 });
const sample = {
    name: "Staging QA",
    email: "no-mail@example.invalid",
    message: "Staging invalid challenge check",
};
const contact = (body, status, opts = {}) =>
    api("/contact", { key: null, body, status, ...opts });
await contact(sample, 403, { gate: false });
await contact(sample, 403, { from: "https://other.invalid" });
await contact(sample, 400);
await contact({ ...sample, captcha: "legacy" }, 400);
const denied = await contact({ ...sample, turnstileToken: randomUUID() }, 400);
assert.ok(["turnstile_failed", "turnstile_expired"].includes(denied.error.code));
log("contact origin, staging access, strict schema and live Turnstile rejection");
await api("/auth/request", {
    body: {},
    from: "https://invalid.example",
    status: 403,
});
await api("/auth/verify", {
    body: { challengeId: randomUUID(), code: "00000000" },
    status: 401,
});
assert.match(await hit("/login"), /<title>DEMLX/);
const publicQuestions = await hit("/data/quizzes.json");
assert.ok(publicQuestions.q2?.questions?.length);
assert.doesNotMatch(JSON.stringify(publicQuestions), /"correct":/);
log("public health, staging gate, sign-in guards, SPA and redacted data");
try {
    run(setup(alice, one) + setup(bob, two));
    assert.equal((await api("/auth/session")).role, "student");
    assert.equal(Object.keys(await api("/courses")).length, 9);
    const lesson = await api("/lessons/l1");
    assert.doesNotMatch(JSON.stringify(lesson), /"(solution|checks)":/);
    await api("/profile", {
        method: "PATCH",
        body: { name: "Staging learner" },
    });
    await post("/admin/users/" + bob + "/status", { disabled: true }, 403);
    await post(
        "/progress",
        { action: "complete", lessonId: "l1", xp: 99 },
        400,
    );
    const done = () =>
        post("/progress", { action: "complete", lessonId: "l1" });
    const scores = await Promise.all([done(), done()]);
    assert.equal(scores[0].xpDelta + scores[1].xpDelta, 10);
    assert.equal((await api("/progress", { key: two })).xp, 0);
    log(
        "catalog, session, profile, role checks, isolation and duplicate completion",
    );
    const exercise = "/lessons/l1/exercises/ex1/";
    const solution = JSON.parse(
        readFileSync("../web/public/data/lessons.json", "utf8"),
    ).l1.blocks.find((x) => x.id === "ex1").solution;
    assert.equal(
        (await post(exercise + "submit", { code: solution })).xpDelta,
        15,
    );
    await api(exercise + "solution", { key: two, body: {} });
    assert.equal(
        (await api(exercise + "submit", { key: two, body: { code: solution } }))
            .xpDelta,
        0,
    );
    await post("/assessments/data-engineering/start", {}, 403);
    const attempt = await post("/quizzes/q2/start", {}, 201);
    assert.ok(attempt.questions.every((q) => !("correct" in q)));
    const payload = {
        attemptId: attempt.attemptId,
        answers: attempt.questions.map(() => 0),
    };
    await api("/quizzes/q2/submit", { key: two, body: payload, status: 404 });
    const results = await Promise.all(
        [1, 2].map(() => post("/quizzes/q2/submit", payload, [200, 409])),
    );
    assert.equal(results.filter((r) => r.xpDelta === 30).length, 1);
    assert.equal((await api("/progress")).xp, 55);
    assert.deepEqual(await api("/leaderboard"), []);
    await api("/preferences", { method: "PATCH", body: { showOnBoard: true } });
    assert.equal(
        (await api("/leaderboard")).some((x) => x.id === alice && x.xp === 55),
        true,
    );
    await post("/notifications/read-all", {}, 204);
    assert.equal((await api("/account/export")).profile.xp, 55);
    log(
        "exercise credit, locked final, quiz ownership, concurrent grading, XP, inbox and export",
    );
    const lib = JSON.parse(
        readFileSync("../web/public/data/courses.json", "utf8"),
    );
    const curricula = JSON.parse(
        readFileSync("../web/public/data/curricula.json", "utf8"),
    );
    for (const course of Object.values(lib).filter(
        (c) => c.stage === "Machine Learning",
    )) {
        for (const item of curricula[course.id].flatMap((m) => m.lessons)) {
            if (item.type === "quiz") {
                const path = "/quizzes/" + item.id;
                const q = await post(path + "/start", {}, 201);
                await post(path + "/submit", {
                    attemptId: q.attemptId,
                    answers: q.questions.map(() => 0),
                });
            } else
                await post("/progress", {
                    action: "complete",
                    lessonId: item.id,
                });
        }
    }
    const final = await post("/assessments/machine-learning/start", {}, 201);
    assert.equal(final.questions.length, 12);
    await post("/assessments/machine-learning/submit", {
        attemptId: final.attemptId,
        answers: final.questions.map(() => 0),
    });
    const certs = await api("/certificates");
    assert.equal(certs.length, 1);
    const link = "/certificates/" + certs[0].id;
    assert.equal((await api(link, { key: null })).type, "participation");
    log(
        "full Machine Learning track, 12-question assessment and certificate verification",
    );
    assert.equal(
        configuration.r2_buckets[0].bucket_name,
        "demlx-staging-avatars",
    );
    const jpeg = readFileSync("test/avatar.jpg");
    const upload = () =>
        api("/profile/avatar", {
            method: "PUT",
            body: {
                avatar: "data:image/jpeg;base64," + jpeg.toString("base64"),
            },
        });
    const { avatar } = await upload();
    assert.match(avatar, /^\/api\/v1\/profile\/avatar\?v=[a-f0-9-]+$/);
    assert.ok(jpeg.equals(await hit(avatar)));
    await hit(avatar, { key: null, status: 401 });
    await hit(avatar, { key: two, status: 404 });
    const replacement = await upload();
    assert.notEqual(replacement.avatar, avatar);
    await hit(avatar, { status: 404 });
    assert.ok(jpeg.equals(await hit(replacement.avatar)));
    await api("/profile/avatar", { method: "DELETE", body: {}, status: 204 });
    await hit(replacement.avatar, { status: 404 });
    log(
        "private R2 upload, byte equality, cross-user isolation, replacement and deletion",
    );

    const mentor = await post("/mentor", {
        text: "Explain what SQL INNER JOIN does in one sentence. Mention matching rows from both tables.",
        intent: "explain",
    });
    assert.equal(mentor.role, "assistant");
    assert.ok(
        mentor.text?.length > 10 &&
            /match|both|shared|common/i.test(mentor.text),
    );
    assert.ok(!/gsk_|<think>|Bearer /i.test(mentor.text));
    assert.deepEqual(Object.keys(mentor).sort(), ["at", "role", "text"]);
    log("Groq Mentor completion and public response shape");
    await post("/auth/logout", { all: true }, 204);
    await api("/auth/session", { status: 401 });
    await api("/account", {
        method: "DELETE",
        key: two,
        body: { confirm: "DELETE" },
        status: 204,
    });
    await api("/auth/session", { key: two, status: 401 });
    log("revocation and account erasure");
} finally {
    const rows = run(
        "DELETE FROM users WHERE id IN ('" +
            alice +
            "','" +
            bob +
            "'); SELECT COUNT(*) AS n FROM users WHERE id IN ('" +
            alice +
            "','" +
            bob +
            "');",
    );
    assert.equal(rows[0].n, 0);
    log("removed both disposable staging fixtures");
}
