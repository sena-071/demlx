// Only the alias with the same-origin API receives a short-lived synthetic
// session. The direct Worker tester bearer never goes to Pages.
export async function browserChecks(studentKey, adminKey) {
    const base = "https://backend.demlx-frontend-preview.pages.dev";
    const make = (
        path,
        { key, body, from = base, method, expected = 200 } = {},
    ) =>
        fetch(base + "/api/v1" + path, {
            method: method ?? (body ? "POST" : "GET"),
            headers: {
                ...(key ? { cookie: "__Host-demlx=" + key } : {}),
                origin: from,
                "Content-Type": "application/json",
            },
            body: body ? JSON.stringify(body) : undefined,
            redirect: "manual",
            signal: AbortSignal.timeout(20000),
        }).then(async (r) => {
            if (r.status !== expected)
                throw Error(
                    path + " expected " + expected + " received " + r.status,
                );
            if (r.headers.has("access-control-allow-origin"))
                throw Error("Unexpected CORS policy");
            return r;
        });
    const check = async (v) => {
        if (!v) throw Error("Unexpected session policy");
    };
    const methods = await (await make("/auth/methods")).json();
    console.log("Provider flags", {
        email: methods.email,
        google: methods.google,
    });
    await make("/auth/session", { expected: 401 });
    await make("/auth/session", {
        key: studentKey,
        from: "https://unrelated.invalid",
        expected: 403,
    });
    await make("/auth/logout", {
        key: studentKey,
        from: "https://unrelated.invalid",
        body: {},
        expected: 403,
    });
    await make("/auth/session", {
        method: "OPTIONS",
        from: "https://unrelated.invalid",
        expected: 403,
    });
    await make("/admin/auth", { key: studentKey, expected: 403 });
    const stats = await (await make("/admin/auth", { key: adminKey })).json();
    await check(stats.activeSessions > 0 && Array.isArray(stats.events24h));
    const session = await (
        await make("/auth/session", { key: studentKey })
    ).json();
    await check(session.role === "student" && session.verified === true);
    if (!methods.email) {
        const noMail = await make("/auth/request", {
            body: { email: "no-send@example.invalid" },
            expected: 503,
        });
        await check((await noMail.json()).error.code === "email_unavailable");
    }
    if (!methods.google) {
        const start = await make("/auth/google/start", {
            body: { intent: "login" },
            expected: 503,
        });
        await check((await start.json()).error.code === "google_unavailable");
    }
    const callback = await make("/auth/google/callback", { expected: 303 });
    const target = new URL(callback.headers.get("location"), base);
    await check(
        target.origin === base &&
            target.pathname === "/login" &&
            !callback.headers.has("set-cookie"),
    );
    const rotation = await make("/auth/rotate", {
        key: studentKey,
        body: {},
        expected: 204,
    });
    const line = rotation.headers.get("set-cookie") ?? "";
    const fresh = line.match(/__Host-demlx=([a-f0-9]{64})/)?.[1];
    await check(
        fresh &&
            fresh !== studentKey &&
            /HttpOnly/i.test(line) &&
            /Secure/i.test(line) &&
            /SameSite=Strict/i.test(line),
    );
    await make("/auth/session", { key: studentKey, expected: 401 });
    await make("/auth/session", { key: fresh });
    await make("/auth/logout", {
        key: fresh,
        body: { all: true },
        expected: 204,
    });
    await make("/auth/session", { key: fresh, expected: 401 });
    console.log(
        "PASS Pages and Worker session, strict origin, admin, Google callback, rotation and revocation",
    );
}
