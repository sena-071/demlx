import {
    mkdir,
    copyFile,
    readdir,
    readFile,
    writeFile,
    rm,
} from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = fileURLToPath(new URL("../", import.meta.url));
const site = path.join(root, "site");
const dist = path.resolve(root, process.argv[2] ?? "../web/dist");
await readFile(path.join(dist, "index.html"));
await rm(site, { force: true, recursive: true });
await mkdir(site);
for (const name of await readdir(dist, { recursive: true })) {
    const key = name.replaceAll("\\", "/");
    if (
        !/^(index\.html|favicon\.png|(?:assets|brand)\/[\w.-]+\.(?:css|js|png|svg|woff2?))$/.test(
            key,
        )
    )
        continue;
    const target = path.join(site, name);
    await mkdir(path.dirname(target), { recursive: true });
    await copyFile(path.join(dist, name), target);
}
await writeFile(
    path.join(site, "_headers"),
    `/*
  X-Content-Type-Options: nosniff
  X-Frame-Options: DENY
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: camera=(), microphone=(), geolocation=()
  Content-Security-Policy: frame-ancestors 'none'; base-uri 'self'; object-src 'none'; form-action 'self'
/assets/*
  Cache-Control: public, max-age=31536000, immutable
`,
);
// Transitional read-only data for the existing home page and library.
// Neither the client bundle nor the static data is an authority on scores.
await mkdir(path.join(site, "data"));
for (const filename of [
    "courses",
    "curricula",
    "lessons",
    "quizzes",
    "sources",
]) {
    const payload = JSON.parse(
        await readFile(
            path.join(root, "../web/public/data", filename + ".json"),
            "utf8",
        ),
    );
    const hidden = new Set([
        "correct",
        "explanation",
        "distractors",
        "checks",
        "solution",
    ]);
    const safe = JSON.stringify(payload, (k, v) =>
        hidden.has(k) ? undefined : v,
    );
    await writeFile(path.join(site, "data", filename + ".json"), safe);
}
console.log(
    "Prepared Cloudflare assets without grading keys or exercise solutions.",
);
