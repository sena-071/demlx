import { avatarUrl } from "./avatars";
import { z } from "zod";
import {
    api,
    sql,
    iso,
    input,
    nameField,
    prefs,
    requireThat,
    seconds,
    type User,
    type Ctx,
} from "./core";

type Row = {
    item: string;
    kind: string;
    score: number;
    total: number;
    at: number;
};
const level = (xp: number) =>
    ["Novice", "Apprentice", "Explorer", "Builder", "Engineer", "Elite"][
        [200, 600, 1200, 2400, 4000].filter((n) => n <= xp).length
    ]!;
function personal(u: User) {
    return {
        name: u.name,
        handle: u.handle,
        bio: u.bio,
        avatar: avatarUrl(u.avatar_key),
        joined: iso(u.joined).slice(0, 10),
        xp: u.xp,
    };
}
async function profile(c: Ctx) {
    const uid = c.get("user").id,
        db = c.env.DB;
    const [account, items, dates, enrollments] = await db.batch([
        sql(db, "SELECT * FROM users WHERE id=?", uid),
        sql(
            db,
            "SELECT item,kind,score,total,at FROM progress WHERE uid=?",
            uid,
        ),
        sql(db, "SELECT day FROM activity WHERE uid=? ORDER BY day DESC", uid),
        sql(db, "SELECT course FROM enrollments WHERE uid=? ORDER BY at", uid),
    ]);
    const u = account!.results[0] as User,
        rows = items!.results as Row[],
        days = (dates!.results as { day: string }[]).map((r) => String(r.day));
    const lessons: Record<string, string> = {},
        exercises: Record<string, boolean> = {},
        quizzes: Record<string, object> = {};
    for (const r of rows) {
        if (r.kind === "lesson") lessons[r.item] = iso(r.at);
        else if (r.kind === "exercise" || r.kind === "practice")
            exercises[r.item] = true;
        else
            quizzes[r.item] = {
                score: r.score,
                total: r.total,
                pct: Math.round((100 * r.score) / r.total),
                at: iso(r.at),
            };
    }
    const today = Math.floor(seconds() / 86400),
        start = days[0] === iso(today * 86400).slice(0, 10) ? today : today - 1;
    let streak = 0;
    while (days[streak] === iso((start - streak) * 86400).slice(0, 10))
        streak++;
    return {
        ...personal(u),
        lessons,
        exercises,
        quizzes,
        streak,
        enrolled: (enrollments!.results as { course: string }[]).map((e) =>
            String(e.course),
        ),
    };
}
api.get("/progress", async (c) => c.json(await profile(c)));
api.get("/profile", async (c) => c.json(await profile(c)));
api.patch("/profile", async (c) => {
    const data = await input(
        c,
        z
            .strictObject({
                name: nameField,
                handle: z
                    .string()
                    .regex(/^[a-zA-Z0-9_-]{3,30}$/)
                    .toLowerCase(),
                bio: z.string().trim().max(500),
            })
            .partial()
            .refine((o) => Object.keys(o).length > 0),
    );
    const db = c.env.DB,
        uid = c.get("user").id;
    const result = await sql(
        db,
        "UPDATE OR IGNORE users SET name=coalesce(?,name),handle=coalesce(?,handle),bio=coalesce(?,bio) WHERE id=?",
        data.name ?? null,
        data.handle ?? null,
        data.bio ?? null,
        uid,
    ).run();
    requireThat(result.meta.changes, 409, "handle_unavailable");
    return c.json(await profile(c));
});
api.get("/preferences", (c) => c.json(prefs(c.get("user"))));
api.patch("/preferences", async (c) => {
    const values = await input(
        c,
        z
            .strictObject({
                dailyGoal: z.number().int().min(1).max(100),
                sidebarHidden: z.boolean(),
                notifyReleases: z.boolean(),
                notifyEvents: z.boolean(),
                notifyDigest: z.boolean(),
                pushAsked: z.boolean(),
                showOnBoard: z.boolean(),
                showBio: z.boolean(),
            })
            .partial(),
    );
    const user = c.get("user");
    const next = await sql(
        c.env.DB,
        "UPDATE users SET preferences=json_patch(preferences,?) WHERE id=? RETURNING preferences",
        JSON.stringify(values),
        user.id,
    ).first<string>("preferences");
    return c.json(prefs({ ...user, preferences: next! }));
});
api.get("/leaderboard", async (c) => {
    const u = c.get("user");
    const list = await c.env.DB.prepare(
        "SELECT id,handle,xp,joined FROM users WHERE disabled=0 AND json_extract(preferences,'$.showOnBoard')=1 ORDER BY xp DESC,id LIMIT 100",
    ).all<Pick<User, "id" | "handle" | "xp" | "joined">>();
    return c.json(
        list.results.map((r) => ({
            id: r.id,
            username: r.handle,
            xp: r.xp,
            joined: iso(r.joined).slice(0, 10),
            you: r.id === u.id,
            level: level(r.xp),
        })),
    );
});
api.get("/certificates", async (c) => {
    const list = await sql(
        c.env.DB,
        "SELECT id,name,track,issued FROM certificates WHERE uid=? ORDER BY issued DESC",
        c.get("user").id,
    ).all<{ id: string; name: string; track: string; issued: number }>();
    return c.json(list.results.map((r) => ({ ...r, issued: iso(r.issued) })));
});
api.get("/notifications", async (c) => {
    const u = c.get("user"),
        p = prefs(u);
    const list = await sql(
        c.env.DB,
        `SELECT id,title,body,kind,at,read FROM notifications WHERE uid=? AND dismissed=0
 AND (kind='account' OR (kind='release' AND ?) OR (kind='event' AND ?)) ORDER BY at DESC LIMIT 100`,
        u.id,
        +p.notifyReleases,
        +p.notifyEvents,
    ).all<{ id: string; at: number; read: number }>();
    return c.json(
        list.results.map((r) => ({
            ...r,
            at: iso(r.at),
            read: Boolean(r.read),
        })),
    );
});
api.post("/notifications/read-all", async (c) => {
    await input(c, z.strictObject({}));
    await sql(
        c.env.DB,
        "UPDATE notifications SET read=1 WHERE uid=? AND read=0",
        c.get("user").id,
    ).run();
    return c.body(null, 204);
});
api.post("/notifications/:id/read", async (c) => {
    const { dismiss } = await input(
        c,
        z.strictObject({ dismiss: z.boolean().optional() }),
    );
    const r = await sql(
        c.env.DB,
        "UPDATE notifications SET read=1,dismissed=max(dismissed,?) WHERE id=? AND uid=?",
        dismiss ? 1 : 0,
        c.req.param("id"),
        c.get("user").id,
    ).run();
    requireThat(r.meta.changes, 404, "not_found");
    return c.body(null, 204);
});
api.get("/account/export", async (c) => {
    const u = c.get("user"),
        db = c.env.DB;
    const tables = [
        "notifications",
        "certificates",
        "activity",
        "reveals",
        "attempts",
    ];
    const records = await db.batch(
        tables.map((t) =>
            sql(
                db,
                t === "attempts"
                    ? "SELECT item,score,total,submitted FROM attempts WHERE uid=? AND submitted IS NOT NULL"
                    : "SELECT * FROM " + t + " WHERE uid=?",
                u.id,
            ),
        ),
    );
    return c.json({
        email: u.email,
        preferences: prefs(u),
        profile: await profile(c),
        ...Object.fromEntries(tables.map((t, i) => [t, records[i]!.results])),
    });
});
api.post("/admin/users/:id/status", async (c) => {
    const admin = c.get("user"),
        id = c.req.param("id");
    requireThat(admin.role === "admin" && admin.id !== id, 403, "forbidden");
    const { disabled } = await input(
        c,
        z.strictObject({ disabled: z.boolean() }),
    );
    const db = c.env.DB;
    const [r] = await db.batch([
        sql(
            db,
            "UPDATE users SET disabled=? WHERE id=? AND role='student'",
            +disabled,
            id,
        ),
        sql(
            db,
            "DELETE FROM sessions WHERE uid=? AND EXISTS(SELECT 1 FROM users WHERE id=? AND disabled=1)",
            id,
            id,
        ),
    ]);
    requireThat(r!.meta.changes, 404, "not_found");
    return c.body(null, 204);
});
