import { z } from "zod";
import { api, open, sql, requireThat, input, quota, iso } from "./core";
import { courses, tracks, scope, issue } from "./library";
import { render } from "./pdf";

const fields = "id,name,track,course,issued,template,template_version";
type Row = {
    id: string;
    name: string;
    track: string;
    course: string | null;
    issued: number;
    template: "PARTICIPATION" | "STANDARD" | "PREMIUM";
    template_version: number;
};
function describe(row: Row) {
    const s = scope(row.track);
    return {
        id: row.id,
        name: row.name,
        title: "Certificate of Participation",
        type: "participation" as const,
        course: s.course,
        track: s.track,
        subject: s.title,
        issued: iso(row.issued),
    };
}
function detail(row: Row, base: string) {
    return {
        ...describe(row),
        template: row.template,
        templateVersion: row.template_version,
        verificationUrl: new URL("/api/v1/certificates/" + row.id, base).href,
    };
}
api.get("/certificates/eligibility", async (c) => {
    const uid = c.get("user").id;
    const db = c.env.DB;
    const [items, issued] = await db.batch<{
        item: string;
        track: string;
        id: string;
    }>([
        sql(db, "SELECT item FROM progress WHERE uid=?", uid),
        sql(db, "SELECT track,id FROM certificates WHERE uid=?", uid),
    ]);
    const done = new Set(items!.results.map((r) => r.item));
    return c.json(
        [
            ...Array.from(courses.keys(), (id) => "course:" + id),
            ...tracks.keys(),
        ].map((key) => {
            const s = scope(key),
                earned = issued!.results.find((r) => r.track === key);
            const completed = s.items.filter((x) => done.has(x)).length;
            return {
                scope: key,
                subject: s.title,
                track: s.track,
                course: s.course,
                required: s.items.length,
                completed,
                eligible: !!earned || completed === s.items.length,
                certificateId: earned?.id ?? null,
            };
        }),
    );
});
api.post("/certificates", async (c) => {
    const { scope: key } = await input(
        c,
        z.strictObject({ scope: z.string().max(90) }),
    );
    const uid = c.get("user").id,
        db = c.env.DB;
    const [, cert] = await db.batch<Row>([
        issue(db, uid, key),
        sql(
            db,
            "SELECT " + fields + " FROM certificates WHERE uid=? AND track=?",
            uid,
            key,
        ),
    ]);
    const row = cert!.results[0];
    requireThat(row, 403, "not_eligible");
    return c.json(detail(row, c.req.url));
});
api.get("/certificates", async (c) => {
    const rows = await sql(
        c.env.DB,
        "SELECT " +
            fields +
            " FROM certificates WHERE uid=? ORDER BY issued DESC,id",
        c.get("user").id,
    ).all<Row>();
    return c.json(rows.results.map((r) => detail(r, c.req.url)));
});
api.get("/certificates/:id/pdf", async (c) => {
    const uid = c.get("user").id;
    const row = await sql(
        c.env.DB,
        "SELECT " + fields + " FROM certificates WHERE uid=? AND id=?",
        uid,
        c.req.param("id"),
    ).first<Row>();
    requireThat(row, 404, "not_found");
    await quota(c, "pdf:" + uid, 10, 60);
    const data = await render(detail(row, c.req.url));
    return new Response(data as unknown as BodyInit, {
        headers: {
            "Content-Type": "application/pdf",
            "Content-Disposition":
                "attachment; filename=DEMLX-" + row.id + ".pdf",
            "Cache-Control": "private, no-store",
        },
    });
});
open.get("/certificates/:id", async (c, next) => {
    if (c.req.param("id") === "eligibility") return next();
    const row = await sql(
        c.env.DB,
        "SELECT " + fields + " FROM certificates WHERE id=?",
        c.req.param("id"),
    ).first<Row>();
    requireThat(row, 404, "not_found");
    return c.json({ ...describe(row), accredited: false });
});
