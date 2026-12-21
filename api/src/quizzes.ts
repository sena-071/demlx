import { z } from "zod";
import {
    api,
    input,
    newId,
    requireThat,
    seconds,
    sql,
    quota,
    iso,
} from "./core";
import {
    assessment,
    quizzes,
    get,
    trackCount,
    trackItems,
    summary,
    version,
    record,
    type Quiz,
} from "./library";

function draw(pool: number, count: number) {
    const ids = Array.from({ length: pool }, (_, i) => i);
    for (let i = 0; i < count; i++) {
        const j =
            i +
            Math.floor(
                (crypto.getRandomValues(new Uint32Array(1))[0]! / 2 ** 32) *
                    (pool - i),
            );
        [ids[i], ids[j]] = [ids[j]!, ids[i]!];
    }
    return ids.slice(0, count);
}
function questions(quiz: Quiz, ids: number[]) {
    return ids.map((i) => {
        const { correct, explanation, distractors, ...publicFields } =
            quiz.questions[i]!;
        return publicFields;
    });
}
type Attempt = {
    id: string;
    item: string;
    version: string;
    question_ids: string;
    expires: number;
    submitted: number | null;
    score: number | null;
    total: number;
};
const submission = z.strictObject({
    attemptId: z.uuid(),
    answers: z.array(z.number().int().min(0).max(20)).min(1).max(100),
});
for (const group of ["quizzes", "assessments"]) {
    const isFinal = group === "assessments";
    const find = (key: string) =>
        isFinal ? assessment(key) : get(quizzes, key);
    api.post("/" + group + "/:id/start", async (c) => {
        await input(c, z.strictObject({}));
        const db = c.env.DB,
            uid = c.get("user").id,
            key = c.req.param("id")!,
            quiz = find(key);
        await quota(c, "attempt:" + uid, 40, 3600);
        if (isFinal) {
            const n = await trackCount(db, uid, key).first<number>("n");
            requireThat(
                n && Math.round((100 * n) / trackItems(key).length) >= 25,
                403,
                "locked",
            );
        }
        const ids = draw(
            quiz.questions.length,
            isFinal ? 12 : quiz.questions.length,
        );
        const id = newId(),
            expires = seconds() + quiz.duration_minutes * 60;
        await sql(
            db,
            "INSERT INTO attempts(id,uid,item,version,question_ids,expires,total) VALUES(?,?,?,?,?,?,?)",
            id,
            uid,
            quiz.id,
            await version(quiz),
            JSON.stringify(ids),
            expires,
            ids.length,
        ).run();
        return c.json(
            {
                ...summary(quiz),
                question_count: ids.length,
                attemptId: id,
                expires: iso(expires),
                questions: questions(quiz, ids),
            },
            201,
        );
    });
    api.post("/" + group + "/:id/submit", async (c) => {
        const { attemptId, answers } = await input(c, submission);
        const db = c.env.DB,
            uid = c.get("user").id,
            quiz = find(c.req.param("id")!);
        const attempt = await sql(
            db,
            "SELECT * FROM attempts WHERE id=? AND uid=? AND item=?",
            attemptId,
            uid,
            quiz.id,
        ).first<Attempt>();
        requireThat(attempt, 404, "not_found");
        requireThat(!attempt.submitted, 409, "already_submitted");
        requireThat(attempt.expires > seconds(), 410, "expired");
        requireThat(
            attempt.version === (await version(quiz)),
            409,
            "content_changed",
        );
        const ids: number[] = JSON.parse(attempt.question_ids);
        requireThat(answers.length === ids.length, 400, "incomplete_answers");
        let score = 0;
        const review = ids.map((id, i) => {
            const q = quiz.questions[id]!;
            requireThat(answers[i]! < q.choices.length, 400, "invalid_choice");
            if (answers[i] === q.correct) score++;
            return {
                correct: q.correct,
                explanation: q.explanation,
                distractors: q.distractors,
            };
        });
        const receipt = newId(),
            total = ids.length,
            pct = Math.round((score * 100) / total);
        // D1 batches are atomic. Only the winning receipt may create or improve a score.
        const [win, before, , after] = await db.batch<{
            xp: number;
            score: number;
            total: number;
            at: number;
        }>([
            sql(
                db,
                "UPDATE attempts SET score=?,submitted=unixepoch(),receipt=? WHERE id=? AND uid=? AND submitted IS NULL AND expires>unixepoch()",
                score,
                receipt,
                attemptId,
                uid,
            ),
            sql(db, "SELECT xp FROM users WHERE id=?", uid),
            sql(
                db,
                `INSERT INTO progress(uid,item,kind,xp,score,total)
 SELECT uid,item,?,30,score,total FROM attempts WHERE receipt=?
 ON CONFLICT(uid,item) DO UPDATE SET score=excluded.score,total=excluded.total,at=excluded.at
 WHERE excluded.score*progress.total >= progress.score*excluded.total`,
                isFinal ? "assessment" : "quiz",
                receipt,
            ),
            sql(
                db,
                "SELECT u.xp,p.score,p.total,p.at FROM progress p JOIN users u ON u.id=p.uid WHERE p.uid=? AND p.item=?",
                uid,
                quiz.id,
            ),
            ...record(db, uid, quiz.course_id),
        ]);
        requireThat(win!.meta.changes, 409, "attempt_closed");
        const best = after!.results[0]!;
        return c.json({
            score,
            total,
            pct,
            passed: pct >= 60,
            xpDelta: best.xp - before!.results[0]!.xp,
            best: {
                score: best.score,
                total: best.total,
                pct: Math.round((best.score * 100) / best.total),
                at: iso(best.at),
            },
            review,
        });
    });
}
