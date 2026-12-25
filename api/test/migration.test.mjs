import { DatabaseSync } from "node:sqlite";
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync, readdirSync } from "node:fs";
const migration = (file) => readFileSync("migrations/" + file, "utf8");
const update = migration("0007_universal_learning.sql");
function prior() {
    const db = new DatabaseSync(":memory:");
    db.exec("PRAGMA foreign_keys=ON");
    for (const file of readdirSync("migrations")
        .sort()
        .filter((x) => /^000[1-6]_/.test(x)))
        db.exec(migration(file));
    db.exec(`
 INSERT INTO users(id,email,name,handle,preferences) VALUES ('u','u@example.invalid','Original','learner','{"dailyGoal":3}');
 UPDATE users SET name='Alias' WHERE id='u';
 INSERT INTO sessions(digest,uid,expires) VALUES ('test','u',unixepoch()+600);
 INSERT INTO enrollments(uid,course) VALUES ('u','python-foundations');
 INSERT INTO progress(uid,item,kind,xp) VALUES ('u','l1','lesson',10);
 INSERT INTO quiz_history VALUES ('attempt','u','q2',4,5,123);
 INSERT INTO certificates(id,uid,name,track,issued,template,template_version)
 VALUES ('award','u','Original','machine-learning',4321,'PREMIUM',2);
 INSERT INTO certificates(id,uid,name,track,issued,course)
 VALUES ('course','u','Original','course:python-foundations',4320,'python-foundations');
 INSERT INTO audit(actor,action,target,detail) VALUES ('test','STATUS_CHANGED','u','{}');
 INSERT INTO mentor_usage(id,uid,plan,model,state,input,output) VALUES ('call','u','FREE','openai/gpt-oss-20b','SUCCESS',50,25);
 INSERT INTO project_work VALUES ('u','pipeline-audit','saved',200);
 INSERT INTO activity(uid) VALUES('u');
 UPDATE policy SET safety_pct=30;
 `);
    return db;
}
test("0007 preserves learners, sessions, XP, settings, private work, quiz history, historical PDFs and usage", () => {
    const db = prior();
    const snapshots = () =>
        [
            "SELECT id,name,preferences,xp FROM users",
            "SELECT * FROM sessions",
            "SELECT * FROM enrollments",
            "SELECT * FROM progress",
            "SELECT * FROM quiz_history",
            "SELECT * FROM certificates",
            "SELECT * FROM audit",
            "SELECT * FROM project_work",
            "SELECT * FROM activity",
            "SELECT id,uid,model,state,ts,input,output FROM mentor_usage",
            "SELECT safety_pct FROM policy",
        ].map((q) => db.prepare(q).all());
    const before = snapshots();
    db.exec(update);
    assert.deepEqual(snapshots(), before);
    assert.equal(
        db.prepare("SELECT registered_name FROM users").get().registered_name,
        "Original",
    );
    assert.deepEqual(db.prepare("PRAGMA foreign_key_check").all(), []);
    const schema = db
        .prepare("SELECT sql FROM sqlite_schema WHERE sql IS NOT NULL")
        .all()
        .map((x) => x.sql)
        .join(" ");
    assert.doesNotMatch(
        schema,
        /subscriptions?|referral|entitlements|rewards|price_cents|free_answers|pro_day|paid_until|\bplans?\b/i,
    );
    assert.equal(
        db.prepare("SELECT student_day FROM mentor_students").get().student_day,
        1,
    );
    db.close();
});
test("0007 stops before dropping any unarchived subscription or referral history", () => {
    for (const insert of [
        "INSERT INTO subscriptions(uid,state) VALUES ('u','PENDING')",
        "INSERT INTO referrals(id,owner,identity_key,status,risk) VALUES ('r','u','test','REVIEW','alias')",
    ]) {
        const db = prior();
        db.exec(insert);
        db.exec("BEGIN");
        assert.throws(() => db.exec(update), /CHECK constraint failed/);
        db.exec("ROLLBACK");
        assert.equal(
            db
                .prepare(
                    "SELECT (SELECT count(*) FROM subscriptions)+(SELECT count(*) FROM referrals) n",
                )
                .get().n,
            1,
        );
        assert.equal(
            db.prepare("SELECT count(*) n FROM certificates").get().n,
            2,
        );
        db.close();
    }
});

test("0008 preserves legacy sessions, users, awards, progress and quiz history", () => {
    const db = prior();
    db.exec(update);
    const snapshots = () =>
        [
            "SELECT id,name,preferences,xp FROM users",
            "SELECT digest,uid,created,expires FROM sessions",
            "SELECT * FROM progress",
            "SELECT * FROM quiz_history",
            "SELECT * FROM certificates",
            "SELECT * FROM audit",
            "SELECT * FROM project_work",
        ].map((q) => db.prepare(q).all());
    const before = snapshots();
    db.exec(migration("0008_auth.sql"));
    assert.deepEqual(snapshots(), before);
    assert.equal(
        db.prepare("SELECT email_login FROM users").get().email_login,
        1,
    );
    assert.equal(
        db.prepare("SELECT verified_at FROM users").get().verified_at,
        null,
    );
    assert.equal(
        db.prepare("SELECT method FROM sessions").get().method,
        "email",
    );
    assert.deepEqual(db.prepare("PRAGMA foreign_key_check").all(), []);
    db.close();
});

test("0009 adds no credentials and preserves Google identities, sessions, results, awards and profiles", () => {
    const db = prior();
    db.exec(update);
    db.exec(migration("0008_auth.sql"));
    db.exec(
        "INSERT INTO google_identities(subject,uid) SELECT 'fixture',id FROM users LIMIT 1",
    );
    const snapshot = () =>
        [
            "users",
            "sessions",
            "progress",
            "quiz_history",
            "certificates",
            "audit",
            "project_work",
            "google_identities",
            "auth_events",
        ].map((t) => db.prepare("SELECT * FROM " + t).all());
    const before = snapshot();
    db.exec(migration("0009_passwords.sql"));
    assert.deepEqual(snapshot(), before);
    assert.equal(
        db.prepare("SELECT count(*) n FROM password_credentials").get().n,
        0,
    );
    assert.deepEqual(db.prepare("PRAGMA foreign_key_check").all(), []);
    db.close();
});
