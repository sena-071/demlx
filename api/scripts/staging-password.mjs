import { randomBytes, randomUUID, createHash } from "node:crypto";
import { execFileSync } from "node:child_process";
import { readFileSync } from "node:fs";
import assert from "node:assert/strict";

const stage = JSON.parse(readFileSync("wrangler.jsonc", "utf8")).env.staging;
assert.equal(stage.name, "demlx-staging");
assert.equal(
    stage.d1_databases[0].database_id,
    "73b718ea-7036-42ed-8706-c5a35860deba",
);
const origin = "https://backend.demlx-frontend-preview.pages.dev";
const hash = (s) => createHash("sha256").update(s).digest("hex");
const key = () => randomBytes(32).toString("hex");
const token = key(),
    password = key(),
    uid = randomUUID(),
    cookie = key();
function run(sql) {
    const rows = JSON.parse(
        execFileSync(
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
            {
                encoding: "utf8",
                stdio: ["ignore", "pipe", "pipe"],
                timeout: 75000,
            },
        ),
    );
    assert.ok(rows.length && rows.every((r) => r.success));
    return rows.at(-1).results;
}
async function check(route, status, body, session) {
    const r = await fetch(origin + "/api/v1/auth/" + route, {
        method: body ? "POST" : "GET",
        headers: {
            origin,
            "content-type": "application/json",
            ...(session ? { cookie: "__Host-demlx=" + session } : {}),
        },
        redirect: "error",
        signal: AbortSignal.timeout(18000),
        body: body && JSON.stringify(body),
    });
    const data = await r.json().catch(() => null);
    if (r.status !== status)
        throw Error(
            route +
                " HTTP " +
                r.status +
                " " +
                (data?.error?.code ?? "") +
                " " +
                (r.headers.get("cf-ray") ?? ""),
        );
    return data;
}
const methods = await check("methods", 200);
assert.equal(
    methods.email,
    false,
    "Skip synthetic test when notification email is configured",
);
assert.equal(methods.password, true);
const insertSession = (k) =>
    `INSERT INTO sessions(digest,uid,expires) VALUES('${hash(k)}','${uid}',unixepoch()+300);`;
try {
    run(`INSERT INTO users(id,email,name,handle) VALUES('${uid}','${uid}@example.invalid','Password QA','pw-${uid.slice(0, 12)}');
 ${insertSession(cookie)}
 INSERT INTO password_links(digest,purpose,uid,email,expires) SELECT '${hash(token)}','reset',id,email,unixepoch()+300 FROM users WHERE id='${uid}';`);
    await check("password/reset", 204, { token, password });
    await check("password/reset", 401, { token, password });
    await check("session", 401, null, cookie);
    console.log(
        "PASS synthetic reset proof, replay denial and old session revocation",
    );
    const fresh = key();
    run(insertSession(fresh));
    await check(
        "password/change",
        401,
        { currentPassword: key(), password: key() },
        fresh,
    );
    await check(
        "password/change",
        204,
        { currentPassword: password, password: key() },
        fresh,
    );
    await check("session", 401, null, fresh);
    console.log("PASS password verification, replacement and revocation");
} finally {
    const rows =
        run(`DELETE FROM users WHERE id='${uid}' AND email='${uid}@example.invalid';
 SELECT count(*) AS n FROM password_credentials WHERE uid='${uid}';`);
    assert.equal(rows[0].n, 0);
    console.log("Removed temporary staging password fixture");
}
