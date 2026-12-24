import { z } from "zod";
import { api, sql, requireThat, input, quota, mac, newId } from "./core";
import { admin, audit } from "./access";
import { get, courses, courseItems } from "./library";

const normalize = (value: string) =>
    value.normalize("NFKC").trim().toLowerCase().replace(/\s+/g, " ");
const answer = z.string().trim().min(1).max(600);
api.post("/admin/challenges", async (c) => {
    admin(c);
    const b = await input(
        c,
        z.strictObject({
            title: z.string().trim().min(3).max(120),
            prompt: z.string().trim().min(10).max(4000),
            dataset: z.url({ protocol: /^https$/ }).max(512),
            answer,
            opens: z.number().int().positive(),
            closes: z.number().int().positive(),
        }),
    );
    requireThat(b.closes > b.opens, 400, "invalid_window");
    const id = newId();
    await c.env.DB.batch([
        sql(
            c.env.DB,
            "INSERT INTO student_challenges VALUES(?,?,?,?,?,?,?)",
            id,
            b.title,
            b.prompt,
            b.dataset,
            await mac(c.env, id + ":" + normalize(b.answer)),
            b.opens,
            b.closes,
        ),
        audit(c, "PUBLISH_CHALLENGE", id, { opens: b.opens, closes: b.closes }),
    ]);
    return c.json({ id }, 201);
});
api.get("/challenges", async (c) =>
    c.json(
        (
            await sql(
                c.env.DB,
                `SELECT id,title,prompt,dataset,opens,closes,150 AS xp,
 EXISTS(SELECT 1 FROM challenge_results WHERE uid=? AND challenge=id) AS completed
 FROM student_challenges WHERE opens<=unixepoch() ORDER BY opens DESC LIMIT 100`,
                c.get("user").id,
            ).all()
        ).results,
    ),
);
api.post("/challenges/:id/submit", async (c) => {
    const uid = c.get("user").id,
        id = c.req.param("id");
    const b = await input(c, z.strictObject({ answer }));
    await quota(c, "challenge:" + uid, 10, 60);
    const db = c.env.DB;
    const hash = await mac(c.env, id + ":" + normalize(b.answer));
    const [state, r] = await db.batch<{ correct: number }>([
        sql(
            db,
            "SELECT answer_digest=? AS correct FROM student_challenges WHERE id=? AND unixepoch()>=opens AND unixepoch()<closes",
            hash,
            id,
        ),
        sql(
            db,
            "INSERT OR IGNORE INTO challenge_results(uid,challenge) SELECT ?,id FROM student_challenges WHERE id=? AND answer_digest=? AND unixepoch()>=opens AND unixepoch()<closes",
            uid,
            id,
            hash,
        ),
    ]);
    requireThat(state!.results.length, 404, "challenge_not_open");
    return c.json({
        correct: !!state!.results[0]!.correct,
        xpDelta: r!.meta.changes ? 150 : 0,
    });
});
api.get("/challenges/:id/leaderboard", async (c) =>
    c.json(
        (
            await sql(
                c.env.DB,
                `SELECT handle,150 AS xp,r.at FROM challenge_results r JOIN users u ON r.uid=u.id WHERE challenge=? AND disabled=0 AND json_extract(preferences,'$.showOnBoard')=1 ORDER BY r.at,u.id LIMIT 100`,
                c.req.param("id"),
            ).all()
        ).results,
    ),
);
api.get("/analytics", async (c) => {
    const uid = c.get("user").id,
        db = c.env.DB;
    const [items, history, days] = await db.batch<{ item: string }>([
        sql(db, "SELECT item FROM progress WHERE uid=?", uid),
        sql(
            db,
            "SELECT item,count(*) attempts,max(round(100.0*score/total)) best FROM quiz_history WHERE uid=? GROUP BY item",
            uid,
        ),
        sql(
            db,
            "SELECT day FROM activity WHERE uid=? ORDER BY day DESC LIMIT 365",
            uid,
        ),
    ]);
    const done = new Set(items!.results.map((x) => x.item));
    return c.json({
        courses: Array.from(courses.keys(), (id) => {
            const all = courseItems(id);
            return {
                id,
                total: all.length,
                completed: all.filter((x) => done.has(x)).length,
            };
        }),
        assessments: history!.results,
        days: days!.results,
    });
});
api.get("/progress/history", async (c) => {
    const before = z.coerce
        .number()
        .int()
        .positive()
        .safeParse(c.req.query("before") ?? Number.MAX_SAFE_INTEGER);
    requireThat(before.success, 400, "invalid_input");
    return c.json(
        (
            await sql(
                c.env.DB,
                "SELECT rowid AS cursor,item,score,total,submitted FROM quiz_history WHERE uid=? AND rowid<? ORDER BY rowid DESC LIMIT 100",
                c.get("user").id,
                before.data,
            ).all()
        ).results,
    );
});
const projects = new Map([
    [
        "pipeline-audit",
        {
            course: "production-pipelines",
            title: "Pipeline recovery audit",
            brief: "Design a replay-safe load. Document partition keys, duplicate detection, a partial failure, reconciliation queries and a rollback rehearsal.",
        },
    ],
    [
        "model-drift",
        {
            course: "models-in-production",
            title: "Model monitoring study",
            brief: "Compare a held-out baseline with shifted observations. Justify alert thresholds, a retraining decision and a rollback plan.",
        },
    ],
]);
api.get("/projects", async (c) => {
    const work = (
        await sql(
            c.env.DB,
            "SELECT project,submission,updated FROM project_work WHERE uid=?",
            c.get("user").id,
        ).all()
    ).results;
    return c.json(
        Array.from(projects, ([id, p]) => ({
            id,
            ...p,
            work: work.find((x) => x.project === id) ?? null,
        })),
    );
});
api.put("/projects/:id", async (c) => {
    const id = c.req.param("id");
    get(projects, id);
    const b = await input(
        c,
        z.strictObject({ submission: z.string().trim().min(1).max(12000) }),
    );
    await sql(
        c.env.DB,
        "INSERT INTO project_work(uid,project,submission) VALUES(?,?,?) ON CONFLICT(uid,project) DO UPDATE SET submission=excluded.submission,updated=unixepoch()",
        c.get("user").id,
        id,
        b.submission,
    ).run();
    return c.body(null, 204);
});
