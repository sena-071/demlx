import { canSend, contactRecipient } from "./mailer";
import { z } from "zod";
import { api, input, sql, requireThat } from "./core";
import { courses, courseItems } from "./library";
import { admin, audit } from "./access";

const int = (lo: number, hi: number) => z.number().int().min(lo).max(hi);
const settings = z
    .strictObject({
        user_day: int(1, 20),
        user_minute: int(1, 4),
        rpm: int(1, 10),
        rpd: int(1, 100),
        tpm: int(1000, 8000),
        tpd: int(1000, 200000),
        input_tpm: int(500, 8000),
        output_tpm: int(500, 8000),
        concurrent: int(1, 4),
        safety_pct: int(10, 90),
    })
    .partial()
    .refine((x) => Object.keys(x).length > 0);
api.get("/admin/settings", async (c) => {
    admin(c);
    return c.json(await c.env.DB.prepare("SELECT * FROM policy").first());
});
api.patch("/admin/settings", async (c) => {
    admin(c);
    const b = await input(c, settings);
    // The strict schema is the entire allowlist of SQL identifiers.
    const db = c.env.DB;
    const [updated] = await db.batch([
        sql(
            db,
            "UPDATE policy SET " +
                Object.keys(b)
                    .map((k) => k + "=?")
                    .join(",") +
                " WHERE id=1 RETURNING *",
            ...Object.values(b),
        ),
        audit(c, "SETTINGS", "policy", b),
    ]);
    return c.json(updated!.results[0]);
});
api.get("/admin/overview", async (c) => {
    admin(c);
    const db = c.env.DB;
    const queries = {
        users: "SELECT count(*) total,count(*) FILTER(WHERE role='student') students,count(*) FILTER(WHERE disabled=1) disabled FROM users",
        activity:
            "SELECT day,count(*) learners FROM activity WHERE day>=date('now','-29 days') GROUP BY day ORDER BY day DESC",
        progress:
            "SELECT kind,count(*) items,count(DISTINCT uid) learners FROM progress GROUP BY kind",
        completions:
            "WITH items AS (SELECT c.key AS course,i.value AS item,json_array_length(c.value) required FROM json_each(?) c,json_each(c.value) i), done AS (SELECT course,uid FROM items JOIN progress USING(item) GROUP BY course,uid HAVING count(*)=max(required)) SELECT course,count(*) learners FROM done GROUP BY course",
        quizzes:
            "SELECT item,count(*) submissions,count(DISTINCT uid) learners,round(avg(100.0*score/total),1) averagePct FROM quiz_history GROUP BY item",
        challenges:
            "SELECT c.id,c.title,count(r.uid) solved FROM student_challenges c LEFT JOIN challenge_results r ON r.challenge=c.id GROUP BY c.id ORDER BY c.opens DESC LIMIT 100",
        certificates:
            "SELECT count(*) total,count(course) courses,count(*)-count(course) tracks FROM certificates",
        usage: "SELECT state,count(*) requests,sum(input) inputTokens,sum(output) outputTokens,sum(measured) measured FROM mentor_usage WHERE ts>unixepoch()-86400 GROUP BY state",
        capacity: "SELECT * FROM mentor_capacity",
        abuse: "SELECT (SELECT count(*) FROM challenges WHERE tries>=5 AND expires>unixepoch()) lockedCodes,(SELECT count(*) FROM mentor_usage WHERE state='LIMITED' AND ts>unixepoch()-86400) providerLimits",
    };
    const result = await db.batch(
        Object.entries(queries).map(([name, q]) =>
            name === "completions"
                ? sql(
                      db,
                      q,
                      JSON.stringify(
                          Object.fromEntries(
                              Array.from(courses.keys(), (id) => [
                                  id,
                                  courseItems(id),
                              ]),
                          ),
                      ),
                  )
                : db.prepare(q),
        ),
    );
    return c.json({
        ...Object.fromEntries(
            Object.keys(queries).map((k, i) => [k, result[i]!.results]),
        ),
        mail: {
            senderConfigured: canSend(c),
            recipientConfigured: !!contactRecipient(c),
            verificationConfigured: !!c.env.TURNSTILE_SECRET_KEY,
        },
    });
});
api.get("/admin/audit", async (c) => {
    admin(c);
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
                "SELECT * FROM audit WHERE seq<? ORDER BY seq DESC LIMIT 100",
                before.data,
            ).all()
        ).results,
    );
});

api.get("/admin/certificates", async (c) => {
    admin(c);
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
                "SELECT rowid AS cursor,id,uid,track AS scope,issued FROM certificates WHERE rowid<? ORDER BY rowid DESC LIMIT 100",
                before.data,
            ).all()
        ).results,
    );
});
