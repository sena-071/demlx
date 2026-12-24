import rawCourses from "../../web/public/data/courses.json";
import rawCurricula from "../../web/public/data/curricula.json";
import rawLessons from "../../web/public/data/lessons.json";
import rawQuizzes from "../../web/public/data/quizzes.json";
import registry from "../../web/public/data/sources.json";
import { api, requireThat, sql, newId, hash } from "./core";

type Course = { id: string; title: string; stage: string };
type Block = {
    type: string;
    id?: string;
    title?: string;
    checks?: string[];
    solution?: string;
    text?: string;
    starter_code?: string;
};
type Lesson = { id: string; title: string; course: string; blocks: Block[] };
export type Question = {
    q: string;
    choices: string[];
    correct: number;
    explanation?: string;
    distractors?: string[];
};
export type Quiz = {
    id: string;
    title: string;
    course_id: string | null;
    stage: string;
    duration_minutes: number;
    questions: Question[];
};
export const courses = new Map<string, Course>(Object.entries(rawCourses));
export const curricula = new Map<
    string,
    { lessons: { type?: string; id: string }[] }[]
>(Object.entries(rawCurricula));
export const lessons = new Map<string, Lesson>(Object.entries(rawLessons));
export const quizzes = new Map<string, Quiz>(Object.entries(rawQuizzes));
export const tracks = new Map([
    ["data-engineering", "Data Engineering"],
    ["machine-learning", "Machine Learning"],
]);
export const courseItems = (id: string) =>
    curricula.get(id)!.flatMap((m) => m.lessons.map((l) => l.id));
export const trackItems = (track: string) =>
    Array.from(courses.values())
        .filter((c) => c.stage === tracks.get(track))
        .flatMap((c) => courseItems(c.id));
export function get<T>(map: Map<string, T>, key: string) {
    const value = map.get(key);
    requireThat(value, 404, "not_found");
    return value;
}
export const publicLesson = (lesson: Lesson) => ({
    ...lesson,
    blocks: lesson.blocks.map(({ solution, checks, ...block }) => block),
});
export function summary({ questions, ...info }: Quiz) {
    return { ...info, question_count: questions.length };
}
export function assessment(track: string): Quiz {
    const stage = get(tracks, track);
    // Follow the owning course, including older quizzes whose stage label drifted.
    const questions = Array.from(quizzes.values())
        .filter((q) => q.course_id && courses.get(q.course_id)?.stage === stage)
        .flatMap((q) => q.questions);
    return {
        id: "assessment:" + track,
        title: stage + " assessment",
        course_id: null,
        stage,
        duration_minutes: 14,
        questions,
    };
}
export const version = (quiz: Quiz) => hash(JSON.stringify(quiz.questions));
export const trackCount = (db: D1Database, uid: string, track: string) =>
    sql(
        db,
        "SELECT count(*) AS n FROM progress WHERE uid=? AND item IN (SELECT value FROM json_each(?))",
        uid,
        JSON.stringify(trackItems(track)),
    );
// These introductory courses award participation on quiz submissions alone.
const quizOnlyCertificates = new Set([
    "python-foundations",
    "statistics-for-ml",
]);
export function scope(key: string) {
    const course = key.startsWith("course:") ? key.slice(7) : null;
    const row = course ? get(courses, course) : null;
    const track = row
        ? Array.from(tracks).find(([, name]) => name === row.stage)![0]
        : key;
    const title = get(tracks, track);
    const quizOnly = !!course && quizOnlyCertificates.has(course);
    const items = course
        ? courseItems(course).filter((id) => !quizOnly || quizzes.has(id))
        : trackItems(track);
    requireThat(items.length > 0, 404, "not_found");
    return { key, course, title: row?.title ?? title, track, items };
}
export function issue(db: D1Database, uid: string, key: string) {
    const s = scope(key);
    return sql(
        db,
        `INSERT INTO certificates(id,uid,name,track,course)
 SELECT ?,u.id,u.registered_name,?,? FROM users u WHERE u.id=? AND u.disabled=0
 AND (SELECT count(*) FROM progress WHERE uid=u.id AND item IN (SELECT value FROM json_each(?)))=?
 ON CONFLICT DO NOTHING`,
        newId(),
        key,
        s.course,
        uid,
        JSON.stringify(s.items),
        s.items.length,
    );
}
export function record(db: D1Database, uid: string, course: string | null) {
    const ops = [sql(db, "INSERT OR IGNORE INTO activity(uid) VALUES(?)", uid)];
    if (course) {
        const key = "course:" + course;
        ops.push(
            sql(
                db,
                "INSERT OR IGNORE INTO enrollments(uid,course) VALUES(?,?)",
                uid,
                course,
            ),
            issue(db, uid, key),
            issue(db, uid, scope(key).track),
        );
    }
    return ops;
}
api.get("/courses/access", (c) =>
    c.json(Object.fromEntries(Array.from(courses.keys(), (id) => [id, true]))),
);
api.get("/courses", (c) => c.json(rawCourses));
api.get("/courses/:id/curriculum", async (c) => {
    const id = c.req.param("id"),
        course = get(curricula, id);
    return c.json(course);
});
api.get("/lessons/:id", async (c) => {
    const lesson = get(lessons, c.req.param("id"));
    return c.json(publicLesson(lesson));
});
api.get("/sources", (c) => c.json(registry.sources));
api.get("/quizzes", (c) =>
    c.json(
        Object.fromEntries(
            Array.from(quizzes, ([key, q]) => [key, summary(q)]),
        ),
    ),
);
api.get("/assessments", async (c) => {
    const counts = await c.env.DB.batch<{ n: number }>(
        Array.from(tracks.keys(), (key) =>
            trackCount(c.env.DB, c.get("user").id, key),
        ),
    );
    return c.json(
        Array.from(tracks.keys(), (key, i) => {
            const pct = Math.round(
                (100 * counts[i]!.results[0]!.n) / trackItems(key).length,
            );
            return {
                ...summary(assessment(key)),
                track: key,
                question_count: 12,
                pct,
                unlocked: pct >= 25,
            };
        }),
    );
});
