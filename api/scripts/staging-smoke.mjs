import { randomBytes, randomUUID, createHash } from "node:crypto";
import { execFileSync } from "node:child_process";
import { readFileSync } from "node:fs";
import assert from "node:assert/strict";
import { browserChecks } from "./staging-auth.mjs";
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
    operator = randomUUID(),
    session = () => randomBytes(32).toString("hex"),
    one = session(),
    two = session(),
    three = session();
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
        "',unixepoch()+600);"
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
              : ct.includes("image/jpeg") || ct.includes("application/pdf")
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
assert.ok(
    ["turnstile_failed", "turnstile_expired"].includes(denied.error.code),
);
log(
    "contact origin, staging access, strict schema and live Turnstile rejection",
);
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
    run(
        setup(alice, one) +
            setup(bob, two) +
            setup(operator, three) +
            "UPDATE users SET role='admin' WHERE id='" +
            operator +
            "';",
    );
    await api("/pricing", { gate: false, key: null, status: 403 });
    for (const path of [
        "/pricing",
        "/me/subscription",
        "/me/referrals",
        "/me/entitlements",
        "/admin/referrals",
    ])
        await api(path, { key: three, status: 404 });
    await api("/admin/users/" + alice + "/subscription", {
        key: three,
        body: {},
        status: 404,
    });
    const initial = await api("/mentor/limits");
    assert.equal(initial.window, "rolling_day");
    assert.deepEqual(initial, await api("/mentor/limits", { key: two }));
    const access = await api("/courses/access");
    assert.equal(Object.keys(access).length, 9);
    assert.ok(Object.values(access).every((x) => x === true));
    for (const course of Object.keys(access))
        assert.ok((await api("/courses/" + course + "/curriculum")).length);
    await api("/lessons/st-l1");
    await api("/lessons/sql-l1");
    await api("/quizzes/sql-q1/start", { body: {}, status: 201 });
    await api("/admin/overview", { status: 403 });
    await api("/admin/settings", { key: three });
    assert.ok(Array.isArray(await api("/challenges")));
    await api("/analytics");
    assert.ok((await api("/projects")).length);
    log(
        "all nine curricula, two learners, projects, analytics and retired API paths",
    );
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
    assert.ok(!(await api("/leaderboard")).some((x) => x.id === alice));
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
    const track = certs.find(
        (x) => !x.course && x.track === "machine-learning",
    );
    assert.ok(track && track.template === "PARTICIPATION");
    const link = "/certificates/" + track.id;
    const verification = await api(link, { key: null, gate: false });
    assert.equal(verification.accredited, false);
    assert.ok(!("email" in verification));
    // Only the public UUID crosses to Pages. No credentials or tester token.
    const view = await fetch(
        "https://backend.demlx-frontend-preview.pages.dev/api/v1" + link,
        { redirect: "error", signal: AbortSignal.timeout(15000) },
    );
    assert.equal(view.status, 200);
    const shown = await view.json();
    assert.equal(shown.id, track.id);
    assert.equal(shown.track, track.subject);
    assert.equal(shown.accredited, false);
    assert.ok(!("email" in shown));
    const pdf = await api(link + "/pdf");
    assert.equal(pdf.subarray(0, 5).toString(), "%PDF-");
    await api(link + "/pdf", { key: two, status: 404 });
    assert.equal(
        (await post("/certificates", { scope: "machine-learning" })).id,
        track.id,
    );
    assert.ok(
        (await api("/admin/certificates", { key: three })).some(
            (x) => x.id === track.id,
        ),
    );
    assert.ok(
        (await api("/certificates")).some(
            (x) => x.id === track.id && x.template === "PARTICIPATION",
        ),
    );
    assert.ok((await api("/progress/history")).length > 0);
    log("common PDF, verification privacy and idempotent issuance");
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
    assert.deepEqual(Object.keys(mentor).sort(), [
        "at",
        "limits",
        "role",
        "text",
    ]);
    assert.equal(mentor.limits.remaining, initial.limit - 1);
    assert.ok(Date.parse(mentor.limits.resetsAt) > Date.now());
    assert.equal((await api("/mentor/limits")).remaining, initial.limit - 1);
    assert.equal(
        (await api("/mentor/limits", { key: two })).remaining,
        initial.limit,
    );
    const overview = await api("/admin/overview", { key: three });
    const { reported_rpd, reported_tpm, observed, day_requests, day_tokens } =
        overview.capacity[0];
    console.log("Groq account response limits", {
        reported_rpd,
        reported_tpm,
        observed,
        day_requests,
        day_tokens,
    });
    log("Groq Mentor completion, account usage and public response shape");
    await browserChecks(one, three);
    // Synthetic proof on the isolated QA account only. No email is sent,
    // no CAPTCHA is faked and no callback is attributed to a provider.
    if (!(await api("/auth/methods")).email) {
        const raw = session(),
            digest = createHash("sha256").update(raw).digest("hex");
        const fresh = session(),
            keyDigest = createHash("sha256").update(fresh).digest("hex");
        run(`INSERT INTO sessions(digest,uid,expires) VALUES('${keyDigest}','${alice}',unixepoch()+300);
        INSERT INTO password_links(digest,purpose,uid,email,expires)
          SELECT '${digest}','reset',id,email,unixepoch()+300 FROM users WHERE id='${alice}' AND email='${alice}@example.invalid';`);
        const body = { token: raw, password: session() };
        await api("/auth/password/reset", { key: null, body, status: 204 });
        await api("/auth/password/reset", { key: null, body, status: 401 });
        await api("/auth/session", { key: fresh, status: 401 });
        assert.equal(
            run(
                `SELECT count(*) n FROM password_credentials WHERE uid='${alice}'`,
            )[0].n,
            1,
        );
        log(
            "Worker password KDF, proof consumption and revocation with a synthetic D1 proof",
        );
    }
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
            "','" +
            operator +
            "'); SELECT COUNT(*) AS n FROM users WHERE id IN ('" +
            alice +
            "','" +
            bob +
            "','" +
            operator +
            "');",
    );
    assert.equal(rows[0].n, 0);
    log("removed all three disposable staging fixtures");
}
