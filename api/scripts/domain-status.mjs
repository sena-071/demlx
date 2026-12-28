// Read-only diagnostics. No Cloudflare login or API credentials. Avoid
// redirects to parking services. Print neither email addresses nor TXT values.
import { resolve } from "node:dns/promises";
import { request } from "node:https";

const domain = "demlx.tech";
// Never print mail keys, report addresses or verification values.
const selector = process.argv[2];
if (selector && !/^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$/i.test(selector)) {
    throw new Error("Expected one public DKIM selector label");
}
function txtSummary(name, values) {
    const strings = values.map((value) =>
        value.replace(/"\s*"/g, "").replace(/^"|"$/g, "").trim(),
    );
    if (name === domain)
        return (
            strings.length +
            " TXT records, " +
            strings.filter((s) => /^v=spf1(?:\s|$)/i.test(s)).length +
            " SPF policies"
        );
    if (name.startsWith("_dmarc."))
        return (
            strings.filter((s) => /^v=DMARC1\s*;/i.test(s)).length +
            " DMARC policies"
        );
    return (
        strings.filter((s) => /(?:^|;)\s*p\s*=\s*[A-Za-z0-9+/]/i.test(s))
            .length + " DKIM records with public keys"
    );
}
async function records(resolver, name, type) {
    const url = new URL(resolver);
    url.searchParams.set("name", name);
    url.searchParams.set("type", type);
    try {
        const r = await fetch(url, {
            headers: { accept: "application/dns-json" },
            redirect: "error",
            signal: AbortSignal.timeout(9000),
        });
        if (!r.ok) throw Error();
        const data = await r.json();
        const found = (data.Answer ?? [])
            .filter((a) => a.type !== 5)
            .map((a) => a.data);
        console.log(
            url.host,
            name,
            type,
            data.Status === 3
                ? "NXDOMAIN"
                : data.Status !== 0
                  ? "DNS error " + data.Status
                  : type === "TXT"
                    ? txtSummary(name, found)
                    : type === "DS"
                      ? found.length + " records"
                      : found.join(", ") || "none",
        );
    } catch {
        console.log(url.host, name, type, "resolver unreachable");
    }
}
async function probe(host) {
    try {
        const addresses = await resolve(host, "A");
        const address = addresses.find(
            (ip) =>
                !/^(?:0|10|127|169\.254|172\.(?:1[6-9]|2\d|3[01])|192\.168|100\.(?:6[4-9]|[789]\d|1[01]\d|12[0-7])|2(?:2[4-9]|[3-5]\d))\./.test(
                    ip,
                ),
        );
        if (!address) {
            console.log(host, "HTTPS skipped, no public IPv4");
            return;
        }
        const result = await new Promise((resolve, reject) => {
            const r = request(
                {
                    hostname: address,
                    servername: host,
                    headers: { Host: host },
                    method: "HEAD",
                    path: "/",
                    signal: AbortSignal.timeout(10000),
                },
                (res) => {
                    const cert = res.socket.getPeerCertificate();
                    const redirected = res.headers.location
                        ? new URL(res.headers.location, "https://" + host)
                              .origin
                        : undefined;
                    res.resume();
                    resolve({
                        https: res.statusCode,
                        validUntil: cert.valid_to,
                        redirectToApex: redirected === "https://demlx.tech",
                    });
                },
            );
            r.on("error", reject);
            r.end();
        });
        console.log(host, result);
    } catch (e) {
        console.log(host, "HTTPS not verified", e.code ?? "unavailable");
    }
}
for (const resolver of [
    "https://cloudflare-dns.com/dns-query",
    "https://dns.google/resolve",
]) {
    await Promise.all(
        ["NS", "DS", "MX", "A", "AAAA", "TXT"].map((type) =>
            records(resolver, domain, type),
        ),
    );
    await records(resolver, "_dmarc." + domain, "TXT");
    if (selector)
        await records(resolver, selector + "._domainkey." + domain, "TXT");
    await Promise.all(
        ["www", "api"].map((sub) => records(resolver, sub + "." + domain, "A")),
    );
}
await Promise.all([domain, "www." + domain, "api." + domain].map(probe));
