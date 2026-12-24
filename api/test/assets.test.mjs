import { test } from "node:test";
import assert from "node:assert/strict";
import { readdirSync, readFileSync } from "node:fs";

test("Cloudflare asset set excludes private files and every grading field", () => {
    const paths = readdirSync("site", { recursive: true, withFileTypes: true });
    for (const item of paths.filter((x) => x.isFile())) {
        assert.ok(!/^(?:\.|.*\.(?:map|env|sql|php|ts|tsx)$)/.test(item.name));
    }
    const read = (name) => readFileSync("site/data/" + name + ".json", "utf8");
    for (const filename of [
        "courses",
        "lessons",
        "quizzes",
        "curricula",
        "sources",
    ]) {
        const data = read(filename);
        assert.doesNotMatch(
            data,
            /"(?:solution|checks|correct|explanation|distractors)"\s*:/,
        );
        const original = JSON.parse(
            readFileSync("../web/public/data/" + filename + ".json", "utf8"),
        );
        assert.deepEqual(Object.keys(JSON.parse(data)), Object.keys(original));
    }
});
test("all author solutions satisfy their declared checks", () => {
    const normalize = (s) =>
        s
            .replace(/#[^\n]*/g, "")
            .replace(/\s+/g, " ")
            .replace(/['"]/g, '"')
            .trim()
            .toLowerCase();
    const lessons = JSON.parse(
        readFileSync("../web/public/data/lessons.json", "utf8"),
    );
    const keys = new Set();
    for (const lesson of Object.values(lessons))
        for (const block of lesson.blocks) {
            if (block.type !== "exercise") continue;
            const key = lesson.id + ":" + block.id;
            assert.ok(block.id && !keys.has(key), key);
            keys.add(key);
            assert.ok(block.checks?.length && block.solution, key);
            for (const fragment of block.checks)
                assert.ok(
                    normalize(fragment) &&
                        normalize(block.solution).includes(normalize(fragment)),
                    key,
                );
        }
    assert.ok(keys.size);
});

test("static catalog retains every lesson block and quiz prompt", () => {
    for (const [name, key] of [
        ["lessons", "blocks"],
        ["quizzes", "questions"],
    ]) {
        const source = JSON.parse(
            readFileSync("../web/public/data/" + name + ".json", "utf8"),
        );
        const preview = JSON.parse(
            readFileSync("site/data/" + name + ".json", "utf8"),
        );
        for (const [id, row] of Object.entries(source))
            assert.equal(preview[id][key].length, row[key].length);
    }
});
