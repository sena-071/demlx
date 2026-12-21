import { z } from "zod";
import { api, input, requireThat, sql } from "./core";
import { get, lessons, record, courses } from "./library";

const command = z.discriminatedUnion("action", [
    z.strictObject({ action: z.literal("enroll"), courseId: z.string() }),
    z.strictObject({
        action: z.enum(["complete", "undo"]),
        lessonId: z.string(),
    }),
]);
api.post("/progress", async (c) => {
    const p = await input(c, command),
        db = c.env.DB,
        uid = c.get("user").id;
    if (p.action === "enroll") {
        const course = get(courses, p.courseId);
        await sql(
            db,
            "INSERT OR IGNORE INTO enrollments(uid,course) VALUES(?,?)",
            uid,
            course.id,
        ).run();
        return c.json({ enrolled: true });
    }
    const l = get(lessons, p.lessonId);
    if (p.action === "undo") {
        const d = await sql(
            db,
            "DELETE FROM progress WHERE uid=? AND item=? AND kind='lesson'",
            uid,
            l.id,
        ).run();
        return c.json({ completed: false, xpDelta: d.meta.changes ? -10 : 0 });
    }
    const [added] = await db.batch([
        sql(
            db,
            "INSERT OR IGNORE INTO progress(uid,item,kind,xp) VALUES(?,?,'lesson',10)",
            uid,
            l.id,
        ),
        ...record(db, uid, l.course),
    ]);
    return c.json({ completed: true, xpDelta: added!.meta.changes ? 10 : 0 });
});

function exercise(lessonId: string, id: string) {
    const lesson = get(lessons, lessonId);
    const block = lesson.blocks.find(
        (b) => (b.type === "exercise" || b.type === "practice") && b.id === id,
    );
    requireThat(block, 404, "not_found");
    const key =
        lesson.id + ":" + (block.type === "practice" ? "practice:" : "") + id;
    return { key, block, course: lesson.course };
}
api.post("/lessons/:lesson/exercises/:id/solution", async (c) => {
    await input(c, z.strictObject({}));
    const { key, block } = exercise(c.req.param("lesson"), c.req.param("id"));
    requireThat(block.solution, 404, "not_found");
    await sql(
        c.env.DB,
        "INSERT OR IGNORE INTO reveals(uid,item) VALUES(?,?)",
        c.get("user").id,
        key,
    ).run();
    return c.json({ solution: block.solution });
});
const norm = (s: string) =>
    s
        .replace(/#[^\n]*/g, "")
        .replace(/\s+/g, " ")
        .replace(/['"]/g, '"')
        .trim()
        .toLowerCase();
api.post("/lessons/:lesson/exercises/:id/submit", async (c) => {
    const { key, block, course } = exercise(
        c.req.param("lesson"),
        c.req.param("id"),
    );
    const uid = c.get("user").id,
        db = c.env.DB;
    if (block.type === "practice") {
        await input(c, z.strictObject({ completed: z.literal(true) }));
        await db.batch([
            sql(
                db,
                "INSERT OR IGNORE INTO progress(uid,item,kind,xp) VALUES(?,?,'practice',0)",
                uid,
                key,
            ),
            ...record(db, uid, course),
        ]);
        return c.json({ correct: true, xpDelta: 0 });
    }
    const { code } = await input(
        c,
        z.strictObject({ code: z.string().min(1).max(16000) }),
    );
    const s = norm(code);
    if (
        !s ||
        !block.checks?.length ||
        !block.checks.every((check) => s.includes(norm(check)))
    )
        return c.json({ correct: false, xpDelta: 0 });
    const [added] = await db.batch<{ xp: number }>([
        sql(
            db,
            `INSERT OR IGNORE INTO progress(uid,item,kind,xp)
 SELECT ?,?,'exercise',CASE WHEN EXISTS (SELECT 1 FROM reveals WHERE uid=? AND item=?) THEN 0 ELSE 15 END RETURNING xp`,
            uid,
            key,
            uid,
            key,
        ),
        ...record(db, uid, course),
    ]);
    return c.json({ correct: true, xpDelta: added!.results[0]?.xp ?? 0 });
});
