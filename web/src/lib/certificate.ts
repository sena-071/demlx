/* ============================================================
   DEMLX — the certificate of participation, in two designs
   One drawing routine serves the preview, the PNG, the PDF and the print,
   so what a learner sees is exactly what comes out. Drawn on a canvas
   rather than composed in HTML: the exported file is pixel-identical to
   the preview. The sheet is A4 landscape in proportion (1400 × 990).

   Every DEMLX certificate is a Certificate of Participation, never an
   accredited qualification or a professional certification, and both
   designs carry the same title, the same words, the same disclaimer and
   the same verification (the certificate's ID and a QR code to its public
   verification page). Only the look differs:
   - standard (Free): the clean sheet - a double hairline frame with red
     corner ticks, the brand X ghosted behind the text;
   - premium (Pro and Referral Pro): a frame banded with a lattice of dots
     (a data grid), two faint neural networks at the sides with one
     activated path in red, and contour lines that settle into the seal,
     the way a model settles into its minimum.
   Which design a certificate gets is the API's to say (see
   web/docs/plans-handoff.md); nothing here decides it.
   ============================================================ */
import { encode } from 'uqr';

export type CertificateDesign = 'standard' | 'premium';

export interface CertificateFields {
  /** the name that appears on the certificate */
  name: string;
  /** what it was earned on, as printed: "Data Engineering track", "Python Foundations course" */
  subject: string;
  /** what that contained, e.g. "4 courses · 52 lessons · 8 quizzes"; may be empty */
  summary: string;
  /** the date it was issued, already formatted */
  date: string;
  /** its identifier, from the API; null while it has not been issued */
  id: string | null;
  /** where its QR code points: the public verification page for `id` */
  verifyUrl: string | null;
  /** a sheet that only shows the design: marked as a sample across it */
  sample?: boolean;
}

/** The artboard, in CSS pixels. Landscape, A4 in proportion. */
export const CERT_W = 1400;
export const CERT_H = 990;

const INK = '#11111A';
const MUTED = '#62626E';
const FAINT = '#9A9AA6';
const LINE = '#E2E2E8';
const RED = '#FF0000';
const PAPER = '#FFFFFF';

const DISPLAY = '"Plus Jakarta Sans", system-ui, sans-serif';
const SANS = '"IBM Plex Sans", system-ui, sans-serif';
const MONO = '"IBM Plex Mono", ui-monospace, monospace';

/** The hollow X from the wordmark, on its own 100×120 grid. */
const X_PATH = 'M0 0h30l20 34.3L70 0h30L65 60l35 60H70l-20-34.3L30 120H0l35-60z';

type Ctx = CanvasRenderingContext2D;

function centred(ctx: Ctx, text: string, y: number) {
  ctx.fillText(text, CERT_W / 2, y);
}

function tracked(ctx: Ctx, text: string, x: number, y: number, space: string) {
  if ('letterSpacing' in ctx) {
    ctx.letterSpacing = space;
    ctx.fillText(text, x, y);
    ctx.letterSpacing = '0px';
  } else {
    /* older canvases: spaces stand in for tracking (TypeScript assumes letterSpacing exists) */
    (ctx as Ctx).fillText(text.split('').join(' '), x, y);
  }
}

/** Sets `weight size family`, shrinking the size until `text` fits `max`. */
function fit(ctx: Ctx, text: string, weight: number, size: number, family: string, max: number, floor: number) {
  ctx.font = `${weight} ${size}px ${family}`;
  while (ctx.measureText(text).width > max && size > floor) {
    size -= 2;
    ctx.font = `${weight} ${size}px ${family}`;
  }
  return ctx.measureText(text).width;
}

/** Draws the brand X, scaled to `height` and centred on (cx, cy). */
function brandX(ctx: Ctx, cx: number, cy: number, height: number, stroke: string, weight: number) {
  const scale = height / 120;
  ctx.save();
  ctx.translate(cx - (100 * scale) / 2, cy - height / 2);
  ctx.scale(scale, scale);
  ctx.strokeStyle = stroke;
  ctx.lineWidth = weight / scale;
  ctx.lineJoin = 'round';
  ctx.stroke(new Path2D(X_PATH));
  ctx.restore();
}

/** The wordmark, centred on `y`, with the X in red. */
function wordmark(ctx: Ctx, y: number, size: number) {
  ctx.font = `700 ${size}px ${DISPLAY}`;
  const word = 'DEML';
  const w = ctx.measureText(word).width;
  const gap = size * 0.2;
  const xh = size * 0.82;
  const total = w + gap + xh * 0.72;
  const startX = (CERT_W - total) / 2;

  ctx.textAlign = 'left';
  ctx.fillStyle = INK;
  ctx.fillText(word, startX, y);
  ctx.textAlign = 'center';
  brandX(ctx, startX + w + gap + (xh * 0.72) / 2, y - size * 0.34, xh, RED, size * 0.13);
}

function circle(ctx: Ctx, x: number, y: number, r: number) {
  ctx.beginPath();
  ctx.arc(x, y, r, 0, Math.PI * 2);
}

/* ---------- what both designs say ---------- */

interface Voice {
  /** the colour of the line naming what it was earned on */
  subject: string;
  /** draws the rule under the name, `width` wide, at `y` */
  rule: (ctx: Ctx, width: number, y: number) => void;
}

function body(ctx: Ctx, f: CertificateFields, voice: Voice) {
  ctx.textAlign = 'center';
  ctx.fillStyle = FAINT;
  ctx.font = `400 20px ${SANS}`;
  centred(ctx, 'This is to certify that', 316);

  ctx.fillStyle = INK;
  const nameW = fit(ctx, f.name, 800, 74, DISPLAY, CERT_W - 300, 32);
  centred(ctx, f.name, 398);
  voice.rule(ctx, Math.min(CERT_W - 300, Math.max(360, nameW + 120)), 430);

  ctx.fillStyle = FAINT;
  ctx.font = `400 20px ${SANS}`;
  centred(ctx, 'has taken part in and completed the', 486);

  ctx.fillStyle = voice.subject;
  fit(ctx, f.subject, 700, 42, DISPLAY, CERT_W - 360, 26);
  centred(ctx, f.subject, 544);

  if (f.summary) {
    ctx.fillStyle = MUTED;
    ctx.font = `400 16px ${MONO}`;
    tracked(ctx, f.summary, CERT_W / 2, 584, '1px');
  }

  ctx.fillStyle = FAINT;
  ctx.font = `400 15.5px ${SANS}`;
  centred(ctx, 'This records participation and completed coursework.', 640);
  centred(ctx, 'It is not an accredited academic qualification or a professional certification.', 664);
}

/** The QR code for `url`, `size` square at (x, y), on its own quiet zone. */
function qr(ctx: Ctx, url: string, x: number, y: number, size: number) {
  const { data } = encode(url, { ecc: 'M', border: 0 });
  const n = data.length;
  const m = size / n;
  ctx.fillStyle = PAPER;
  ctx.fillRect(x - m * 4, y - m * 4, size + m * 8, size + m * 8);
  ctx.fillStyle = INK;
  for (let r = 0; r < n; r += 1) {
    for (let c = 0; c < n; c += 1) {
      /* each dark module slightly overdrawn, so scaled modules leave no seams */
      if (data[r][c]) ctx.fillRect(x + c * m, y + r * m, m + 0.35, m + 0.35);
    }
  }
}

/** The issued date, the ID and the QR code: the same on both designs. */
function footer(ctx: Ctx, f: CertificateFields, qrFrame?: (x: number, y: number, size: number) => void) {
  const left = 150;
  ctx.textAlign = 'left';
  ctx.fillStyle = FAINT;
  ctx.font = `500 12px ${MONO}`;
  tracked(ctx, 'ISSUED', left, 772, '2px');
  tracked(ctx, 'CERTIFICATE ID', left, 836, '2px');

  ctx.fillStyle = INK;
  ctx.font = `500 18px ${SANS}`;
  ctx.fillText(f.date, left, 798);
  if (f.id) {
    ctx.font = `400 14px ${MONO}`;
    ctx.fillText(f.id, left, 860);
  } else {
    ctx.fillStyle = FAINT;
    ctx.font = `400 14px ${SANS}`;
    ctx.fillText('Given when DEMLX issues this certificate', left, 860);
  }

  const size = 120;
  const x = CERT_W - 150 - size;
  const y = 742;
  if (f.verifyUrl) {
    qr(ctx, f.verifyUrl, x, y, size);
  } else {
    /* no record yet, so no code that could claim to verify one */
    ctx.save();
    ctx.strokeStyle = LINE;
    ctx.setLineDash([5, 5]);
    ctx.strokeRect(x + 0.5, y + 0.5, size - 1, size - 1);
    ctx.restore();
    ctx.textAlign = 'center';
    ctx.fillStyle = FAINT;
    ctx.font = `400 12.5px ${SANS}`;
    ctx.fillText('Verification code', x + size / 2, y + size / 2 - 4);
    ctx.fillText('added when issued', x + size / 2, y + size / 2 + 14);
  }
  qrFrame?.(x, y, size);
  ctx.textAlign = 'center';
  ctx.fillStyle = FAINT;
  ctx.font = `500 11px ${MONO}`;
  tracked(ctx, 'SCAN TO VERIFY', x + size / 2, y + size + 26, '2px');
}

/** A sheet that only shows the design says so, across it and in the corner. */
function sampleMark(ctx: Ctx) {
  ctx.save();
  ctx.translate(CERT_W / 2, CERT_H / 2);
  ctx.rotate(-0.33);
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillStyle = 'rgba(255,0,0,.08)';
  ctx.font = `800 200px ${DISPLAY}`;
  tracked(ctx, 'SAMPLE', 0, 0, '24px');
  ctx.restore();
  ctx.textAlign = 'right';
  ctx.textBaseline = 'alphabetic';
  ctx.fillStyle = RED;
  ctx.font = `500 12px ${MONO}`;
  tracked(ctx, 'SAMPLE · NOT ISSUED', CERT_W - 96, 104, '2px');
  ctx.textAlign = 'center';
}

/* ---------- standard: the clean sheet ---------- */

function standard(ctx: Ctx, f: CertificateFields) {
  /* paper, with the faintest warmth at the top */
  ctx.fillStyle = PAPER;
  ctx.fillRect(0, 0, CERT_W, CERT_H);
  const wash = ctx.createLinearGradient(0, 0, 0, 360);
  wash.addColorStop(0, 'rgba(255,0,0,.045)');
  wash.addColorStop(1, 'rgba(255,0,0,0)');
  ctx.fillStyle = wash;
  ctx.fillRect(0, 0, CERT_W, 360);

  /* the brand X, ghosted, holding the middle of the sheet */
  brandX(ctx, CERT_W / 2, CERT_H / 2 + 6, 470, 'rgba(255,0,0,.028)', 26);

  /* a red edge, then a double frame with red corner ticks */
  ctx.fillStyle = RED;
  ctx.fillRect(0, 0, 13, CERT_H);
  ctx.strokeStyle = LINE;
  ctx.lineWidth = 1;
  ctx.strokeRect(44.5, 40.5, CERT_W - 89, CERT_H - 81);
  ctx.strokeRect(56.5, 52.5, CERT_W - 113, CERT_H - 105);
  const corners: [number, number, number, number][] = [
    [44.5, 40.5, 1, 1], [CERT_W - 44.5, 40.5, -1, 1],
    [44.5, CERT_H - 40.5, 1, -1], [CERT_W - 44.5, CERT_H - 40.5, -1, -1],
  ];
  ctx.strokeStyle = RED;
  ctx.lineWidth = 2;
  corners.forEach(([x, y, dx, dy]) => {
    ctx.beginPath();
    ctx.moveTo(x + 26 * dx, y);
    ctx.lineTo(x, y);
    ctx.lineTo(x, y + 26 * dy);
    ctx.stroke();
  });

  /* masthead */
  wordmark(ctx, 152, 30);
  ctx.fillStyle = MUTED;
  ctx.font = `500 15px ${MONO}`;
  tracked(ctx, 'CERTIFICATE OF PARTICIPATION', CERT_W / 2, 212, '7px');
  ctx.strokeStyle = RED;
  ctx.lineWidth = 1.5;
  ctx.beginPath();
  ctx.moveTo(CERT_W / 2 - 46, 238);
  ctx.lineTo(CERT_W / 2 + 46, 238);
  ctx.stroke();

  body(ctx, f, {
    subject: RED,
    rule: (c, width, y) => {
      c.strokeStyle = LINE;
      c.lineWidth = 1;
      c.beginPath();
      c.moveTo((CERT_W - width) / 2, y);
      c.lineTo((CERT_W + width) / 2, y);
      c.stroke();
    },
  });

  /* the seal */
  const sy = 806;
  ctx.strokeStyle = RED;
  ctx.lineWidth = 2;
  circle(ctx, CERT_W / 2, sy, 56);
  ctx.stroke();
  ctx.strokeStyle = 'rgba(255,0,0,.35)';
  ctx.lineWidth = 1;
  circle(ctx, CERT_W / 2, sy, 47);
  ctx.stroke();
  brandX(ctx, CERT_W / 2, sy, 46, RED, 5);

  footer(ctx, f);
}

/* ---------- premium: data and models, drawn finely ---------- */

/** A small network: `layers` node counts across `xs`, spread over [top, bottom];
    `path` picks one node per layer to draw as the activated route. */
function network(ctx: Ctx, xs: number[], layers: number[], top: number, bottom: number, path: number[]) {
  const nodes = layers.map((count, l) => Array.from({ length: count }, (_, i) => ({
    x: xs[l], y: top + ((bottom - top) * (i + 1)) / (count + 1),
  })));
  ctx.lineWidth = 1;
  ctx.strokeStyle = 'rgba(17,17,26,.06)';
  for (let l = 0; l < nodes.length - 1; l += 1) {
    nodes[l].forEach(a => nodes[l + 1].forEach(b => {
      ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
    }));
  }
  ctx.strokeStyle = 'rgba(255,0,0,.4)';
  ctx.lineWidth = 1.3;
  for (let l = 0; l < nodes.length - 1; l += 1) {
    const a = nodes[l][path[l]];
    const b = nodes[l + 1][path[l + 1]];
    ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
  }
  nodes.forEach((layer, l) => layer.forEach((n, i) => {
    const on = path[l] === i;
    circle(ctx, n.x, n.y, on ? 4.6 : 5.2);
    ctx.fillStyle = on ? RED : PAPER;
    ctx.fill();
    if (!on) {
      ctx.strokeStyle = 'rgba(17,17,26,.2)';
      ctx.lineWidth = 1;
      ctx.stroke();
    }
  }));
}

function premium(ctx: Ctx, f: CertificateFields) {
  ctx.fillStyle = PAPER;
  ctx.fillRect(0, 0, CERT_W, CERT_H);

  /* the band between the outer and inner frames: a lattice of dots */
  const o = 34;
  const i = 64;
  ctx.fillStyle = 'rgba(17,17,26,.17)';
  for (let y = o + 8; y < CERT_H - o; y += 12) {
    for (let x = o + 8; x < CERT_W - o; x += 12) {
      const inside = x > i - 4 && x < CERT_W - i + 4 && y > i - 4 && y < CERT_H - i + 4;
      if (!inside) { circle(ctx, x, y, 0.95); ctx.fill(); }
    }
  }
  ctx.lineWidth = 1;
  ctx.strokeStyle = 'rgba(17,17,26,.55)';
  ctx.strokeRect(o + 0.5, o + 0.5, CERT_W - 2 * o - 1, CERT_H - 2 * o - 1);
  ctx.strokeStyle = 'rgba(17,17,26,.28)';
  ctx.strokeRect(i + 0.5, i + 0.5, CERT_W - 2 * i - 1, CERT_H - 2 * i - 1);
  ctx.strokeStyle = LINE;
  ctx.strokeRect(i + 8.5, i + 8.5, CERT_W - 2 * i - 17, CERT_H - 2 * i - 17);

  /* each corner of the band holds a node, joined to both frames */
  const mid = (o + i) / 2;
  ([[mid, mid], [CERT_W - mid, mid], [mid, CERT_H - mid], [CERT_W - mid, CERT_H - mid]] as const).forEach(([x, y]) => {
    ctx.fillStyle = PAPER;
    ctx.fillRect(x - 13, y - 13, 26, 26);
    ctx.strokeStyle = 'rgba(17,17,26,.35)';
    ctx.lineWidth = 1;
    ctx.strokeRect(x - 12.5, y - 12.5, 25, 25);
    circle(ctx, x, y, 3.4);
    ctx.fillStyle = RED;
    ctx.fill();
  });

  /* two faint networks at the sides, each with one activated path */
  network(ctx, [118, 178, 238], [4, 6, 4], 300, 700, [1, 3, 2]);
  network(ctx, [CERT_W - 238, CERT_W - 178, CERT_W - 118], [4, 6, 4], 300, 700, [2, 2, 1]);

  /* contour lines settling into the seal, and the steps taken down them */
  const sx = CERT_W / 2;
  const sy = 806;
  ctx.save();
  ctx.translate(sx, sy);
  ctx.rotate(-0.2);
  ctx.strokeStyle = 'rgba(255,0,0,.11)';
  ctx.lineWidth = 1;
  for (let k = 0; k < 6; k += 1) {
    ctx.beginPath();
    ctx.ellipse(0, 0, 84 + k * 27, 36 + k * 11, 0, 0, Math.PI * 2);
    ctx.stroke();
  }
  const steps: [number, number][] = [[-212, 44], [-160, 52], [-118, 40], [-86, 24], [-66, 10]];
  ctx.setLineDash([3, 4]);
  ctx.strokeStyle = 'rgba(255,0,0,.35)';
  ctx.beginPath();
  steps.forEach(([x, y], n) => (n ? ctx.lineTo(x, y) : ctx.moveTo(x, y)));
  ctx.stroke();
  ctx.setLineDash([]);
  steps.forEach(([x, y]) => { circle(ctx, x, y, 2.4); ctx.fillStyle = 'rgba(255,0,0,.55)'; ctx.fill(); });
  ctx.restore();

  /* masthead: the wordmark, a node between two rules, the title */
  wordmark(ctx, 150, 30);
  ctx.strokeStyle = 'rgba(17,17,26,.3)';
  ctx.lineWidth = 1;
  ctx.beginPath();
  ctx.moveTo(CERT_W / 2 - 120, 186); ctx.lineTo(CERT_W / 2 - 12, 186);
  ctx.moveTo(CERT_W / 2 + 12, 186); ctx.lineTo(CERT_W / 2 + 120, 186);
  ctx.stroke();
  circle(ctx, CERT_W / 2, 186, 4);
  ctx.fillStyle = RED;
  ctx.fill();
  ctx.fillStyle = INK;
  ctx.font = `600 17px ${DISPLAY}`;
  tracked(ctx, 'CERTIFICATE OF PARTICIPATION', CERT_W / 2, 232, '9px');

  body(ctx, f, {
    subject: INK,
    rule: (c, width, y) => {
      const w = Math.min(560, width - 40);
      c.strokeStyle = RED;
      c.lineWidth = 1.2;
      c.beginPath();
      c.moveTo((CERT_W - w) / 2 + 4, y);
      c.lineTo((CERT_W + w) / 2 - 4, y);
      c.stroke();
      [(CERT_W - w) / 2, (CERT_W + w) / 2].forEach(x => {
        circle(c, x, y, 3.4);
        c.fillStyle = PAPER; c.fill();
        c.stroke();
      });
    },
  });

  /* the seal: a ring of fine ticks around the brand X, on the minimum */
  circle(ctx, sx, sy, 60);
  ctx.fillStyle = PAPER;
  ctx.fill();
  ctx.strokeStyle = RED;
  ctx.lineWidth = 1.5;
  circle(ctx, sx, sy, 58);
  ctx.stroke();
  ctx.strokeStyle = 'rgba(255,0,0,.55)';
  ctx.lineWidth = 1;
  for (let t = 0; t < 48; t += 1) {
    const a = (t / 48) * Math.PI * 2;
    ctx.beginPath();
    ctx.moveTo(sx + Math.cos(a) * 49, sy + Math.sin(a) * 49);
    ctx.lineTo(sx + Math.cos(a) * 54, sy + Math.sin(a) * 54);
    ctx.stroke();
  }
  ctx.strokeStyle = 'rgba(255,0,0,.35)';
  circle(ctx, sx, sy, 45);
  ctx.stroke();
  brandX(ctx, sx, sy, 42, RED, 4.5);

  footer(ctx, f, (x, y, size) => {
    /* fine red ticks at the code's corners */
    ctx.strokeStyle = RED;
    ctx.lineWidth = 1.2;
    const g = 10;
    const l = 12;
    ([[x - g, y - g, 1, 1], [x + size + g, y - g, -1, 1], [x - g, y + size + g, 1, -1], [x + size + g, y + size + g, -1, -1]] as const)
      .forEach(([cx, cy, dx, dy]) => {
        ctx.beginPath();
        ctx.moveTo(cx + l * dx, cy); ctx.lineTo(cx, cy); ctx.lineTo(cx, cy + l * dy);
        ctx.stroke();
      });
  });
}

/**
 * Paints the certificate at `scale` in `design`. It is always light: it is
 * made to be printed, and a black page is not.
 */
export function drawCertificate(
  canvas: HTMLCanvasElement,
  fields: CertificateFields,
  scale = 1,
  design: CertificateDesign = 'standard',
): void {
  const ctx = canvas.getContext('2d');
  if (!ctx) return;
  canvas.width = Math.round(CERT_W * scale);
  canvas.height = Math.round(CERT_H * scale);
  ctx.setTransform(scale, 0, 0, scale, 0, 0);
  ctx.textAlign = 'center';
  ctx.textBaseline = 'alphabetic';
  if (design === 'premium') premium(ctx, fields);
  else standard(ctx, fields);
  if (fields.sample) sampleMark(ctx);
}

/** Waits for the display fonts, so the canvas never draws in a fallback. */
export async function fontsReady(): Promise<void> {
  try {
    await document.fonts.ready;
  } catch {
    /* older browsers: draw with whatever is loaded */
  }
}

function save(url: string, filename: string) {
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  document.body.append(a);
  a.click();
  a.remove();
}

/** Saves the certificate as a PNG at print resolution (2800 × 1980). */
export function downloadCertificate(fields: CertificateFields, filename: string, design: CertificateDesign = 'standard'): void {
  const canvas = document.createElement('canvas');
  drawCertificate(canvas, fields, 2, design);
  save(canvas.toDataURL('image/png'), filename);
}

/** Saves the certificate as a one-page A4 landscape PDF (lib/pdf.ts). */
export async function downloadCertificatePdf(
  fields: CertificateFields, filename: string, design: CertificateDesign = 'standard',
): Promise<void> {
  const { pdfFromJpeg } = await import('@/lib/pdf');
  const canvas = document.createElement('canvas');
  drawCertificate(canvas, fields, 2, design);
  const jpeg = await new Promise<Blob | null>(done => canvas.toBlob(done, 'image/jpeg', 0.92));
  if (!jpeg) throw new Error('The certificate could not be encoded.');
  const pdf = pdfFromJpeg(new Uint8Array(await jpeg.arrayBuffer()), canvas.width, canvas.height,
    `Certificate of Participation - ${fields.subject} - ${fields.name}`);
  const url = URL.createObjectURL(pdf);
  save(url, filename);
  window.setTimeout(() => URL.revokeObjectURL(url), 10000);
}
