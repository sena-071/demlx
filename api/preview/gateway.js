// Expose only contact submission and public certificate verification.
export default {
    async fetch(request, env) {
        const url = new URL(request.url);
        if (!url.pathname.startsWith("/api/")) return env.ASSETS.fetch(request);
        const error = (status, code) =>
            Response.json(
                { error: { code, requestId: crypto.randomUUID() } },
                { status, headers: { "Cache-Control": "no-store" } },
            );
        if (
            request.method === "GET" &&
            /^\/api\/v1\/certificates\/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/.test(
                url.pathname,
            )
        ) {
            try {
                const r = await env.CONTACT.fetch(
                    new Request(url.origin + url.pathname, {
                        redirect: "manual",
                    }),
                );
                if (!r.ok) return r;
                // The current verification UI displays "track" as the award subject.
                // A course certificate must never imply completion of its whole track.
                const { id, name, type, title, subject, issued, accredited } =
                    await r.json();
                return Response.json(
                    {
                        id,
                        name,
                        type,
                        title,
                        track: subject,
                        subject,
                        issued,
                        accredited,
                    },
                    {
                        headers: {
                            "Cache-Control": "private, no-store",
                            "Referrer-Policy": "no-referrer",
                        },
                    },
                );
            } catch {
                return error(503, "verification_unavailable");
            }
        }
        if (url.pathname !== "/api/v1/contact") return error(404, "not_found");
        if (request.headers.get("Origin") !== url.origin)
            return error(403, "invalid_origin");
        if (request.method === "OPTIONS")
            return new Response(null, {
                status: 204,
                headers: {
                    Allow: "POST, OPTIONS",
                    "Cache-Control": "no-store",
                },
            });
        if (request.method !== "POST") return error(400, "post_required");
        const headers = new Headers({ Origin: url.origin });
        for (const field of [
            "Content-Type",
            "Content-Encoding",
            "CF-Connecting-IP",
        ]) {
            const value = request.headers.get(field);
            if (value) headers.set(field, value);
        }
        try {
            if (!env.CONTACT) return error(503, "contact_unavailable");
            return await env.CONTACT.fetch(
                new Request(url.origin + url.pathname, {
                    method: "POST",
                    headers,
                    body: request.body,
                    redirect: "manual",
                }),
            );
        } catch {
            return error(503, "contact_unavailable");
        }
    },
};
