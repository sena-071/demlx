import { PDFDocument, StandardFonts, rgb } from "pdf-lib";
import fontkit from "@pdf-lib/fontkit";
import qr from "qrcode-generator";
import latin from "@fontsource/noto-sans/files/noto-sans-latin-400-normal.woff";
import arabic from "@fontsource/noto-sans-arabic/files/noto-sans-arabic-arabic-400-normal.woff";

export async function render(d: {
    title: string;
    subject: string;
    name: string;
    issued: string;
    id: string;
    verificationUrl: string;
    template: string;
    templateVersion: number;
}) {
    const doc = await PDFDocument.create();
    doc.setTitle(d.title);
    doc.setCreator("DEMLX");
    doc.setAuthor("DEMLX");
    const page = doc.addPage([842, 595]),
        // Only pre-launch records can request the original unframed layout.
        framed = d.template !== "STANDARD";
    const ink = rgb(0.07, 0.085, 0.12),
        muted = rgb(0.28, 0.31, 0.36),
        red = rgb(0.88, 0, 0.01);
    const bold = await doc.embedFont(StandardFonts.HelveticaBold),
        regular = await doc.embedFont(StandardFonts.Helvetica);
    const face = framed
        ? await doc.embedFont(StandardFonts.TimesRomanBold)
        : bold;
    const accent = d.templateVersion === 2 ? ink : red;
    const text = (
        value: string,
        y: number,
        size: number,
        font = regular,
        color = ink,
        x = 58,
    ) => page.drawText(value, { x, y, size, font, color });
    page.drawRectangle({ x: 0, y: 581, width: 842, height: 14, color: accent });
    if (framed)
        page.drawRectangle({
            x: 24,
            y: 24,
            width: 794,
            height: 543,
            borderWidth: 1,
            borderColor: accent,
        });
    text("DEMLX", 506, 24, bold, red);
    text(d.title, 420, 43, face);
    text("Presented to", 366, 15, regular, muted);
    let nameFont = bold;
    if (/[^\x20-\x7e]/.test(d.name)) {
        doc.registerFontkit(fontkit);
        nameFont = await doc.embedFont(
            new Uint8Array(/\p{Script=Arabic}/u.test(d.name) ? arabic : latin),
            { subset: true },
        );
    }
    text(
        d.name,
        309,
        Math.min(34, 700 / nameFont.widthOfTextAtSize(d.name, 1)),
        nameFont,
    );
    text("For participation in", 257, 15, regular, muted);
    text(d.subject, 218, 24, bold);
    text("Issued " + d.issued.slice(0, 10), 144, 13, bold);
    text("Certificate ID   " + d.id, 115, 11);
    text(
        "Scan to verify issuance. This record does not confer academic accreditation.",
        75,
        11,
        regular,
        muted,
    );
    const code = qr(0, "M");
    code.addData(d.verificationUrl);
    code.make();
    const n = code.getModuleCount(),
        step = 135 / n;
    for (let y = 0; y < n; y++)
        for (let x = 0; x < n;) {
            if (!code.isDark(y, x)) {
                x++;
                continue;
            }
            const start = x;
            while (x < n && code.isDark(y, x)) x++;
            page.drawRectangle({
                x: 645 + start * step,
                y: 61 + (n - y - 1) * step,
                width: (x - start) * step,
                height: step,
                color: ink,
            });
        }
    return doc.save({ useObjectStreams: false });
}
