/* ============================================================
   DEMLX — the participation certificate
   One drawing routine serves the preview, the download and the print,
   so what a learner sees is exactly what comes out. Drawn on a canvas
   rather than composed in HTML: no extra dependency, and the exported
   file is pixel-identical to the preview.
   ============================================================ */

export interface CertificateFields {
  /** the name that appears on the certificate */
  name: string;
  /** the track it was earned on, e.g. "Data Engineering" */
  track: string;
  /** what the track contained, e.g. "4 courses · 52 lessons · 8 quizzes" */
  summary: string;
  /** the date it was issued, already formatted */
  date: string;
}

/** The artboard, in CSS pixels. Landscape, close to A4. */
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

function centred(ctx: CanvasRenderingContext2D, text: string, y: number) {
  ctx.fillText(text, CERT_W / 2, y);
}

function tracked(ctx: CanvasRenderingContext2D, text: string, y: number, space: string) {
  if ('letterSpacing' in ctx) {
    ctx.letterSpacing = space;
    centred(ctx, text, y);
    ctx.letterSpacing = '0px';
  } else {
    centred(ctx, text.split('').join(' '), y);
  }
}

/** Draws the brand X, scaled to `height` and centred on (cx, cy). */
function brandX(
  ctx: CanvasRenderingContext2D,
  cx: number, cy: number, height: number,
  stroke: string, weight: number,
) {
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
function wordmark(ctx: CanvasRenderingContext2D, y: number, size: number) {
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

/**
 * Paints the certificate at `scale`. The certificate is always light:
 * it is made to be printed, and a black page is not.
 */
export function drawCertificate(
  canvas: HTMLCanvasElement,
  fields: CertificateFields,
  scale = 1,
): void {
  const ctx = canvas.getContext('2d');
  if (!ctx) return;

  canvas.width = Math.round(CERT_W * scale);
  canvas.height = Math.round(CERT_H * scale);
  ctx.setTransform(scale, 0, 0, scale, 0, 0);
  ctx.textAlign = 'center';
  ctx.textBaseline = 'alphabetic';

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
  tracked(ctx, 'CERTIFICATE OF PARTICIPATION', 212, '7px');

  ctx.strokeStyle = RED;
  ctx.lineWidth = 1.5;
  ctx.beginPath();
  ctx.moveTo(CERT_W / 2 - 46, 238);
  ctx.lineTo(CERT_W / 2 + 46, 238);
  ctx.stroke();

  /* the learner */
  ctx.fillStyle = FAINT;
  ctx.font = `400 20px ${SANS}`;
  centred(ctx, 'This is to certify that', 320);

  ctx.fillStyle = INK;
  let size = 74;
  ctx.font = `800 ${size}px ${DISPLAY}`;
  while (ctx.measureText(fields.name).width > CERT_W - 300 && size > 32) {
    size -= 2;
    ctx.font = `800 ${size}px ${DISPLAY}`;
  }
  centred(ctx, fields.name, 404);

  const nameW = Math.min(CERT_W - 300, Math.max(360, ctx.measureText(fields.name).width + 120));
  ctx.strokeStyle = LINE;
  ctx.lineWidth = 1;
  ctx.beginPath();
  ctx.moveTo((CERT_W - nameW) / 2, 436);
  ctx.lineTo((CERT_W + nameW) / 2, 436);
  ctx.stroke();

  /* what they did */
  ctx.fillStyle = FAINT;
  ctx.font = `400 20px ${SANS}`;
  centred(ctx, 'has taken part in and completed the', 496);

  ctx.fillStyle = RED;
  ctx.font = `700 42px ${DISPLAY}`;
  centred(ctx, `${fields.track} track`, 556);

  ctx.fillStyle = MUTED;
  ctx.font = `400 16px ${MONO}`;
  tracked(ctx, fields.summary, 598, '1px');

  ctx.fillStyle = FAINT;
  ctx.font = `400 15.5px ${SANS}`;
  centred(ctx, 'This records participation and completed coursework.', 664);
  centred(ctx, 'It is not an accredited qualification.', 688);

  /* the seal, between the two footer rules */
  const sealY = 820;
  ctx.strokeStyle = RED;
  ctx.lineWidth = 2;
  ctx.beginPath();
  ctx.arc(CERT_W / 2, sealY, 56, 0, Math.PI * 2);
  ctx.stroke();
  ctx.strokeStyle = 'rgba(255,0,0,.35)';
  ctx.lineWidth = 1;
  ctx.beginPath();
  ctx.arc(CERT_W / 2, sealY, 47, 0, Math.PI * 2);
  ctx.stroke();
  brandX(ctx, CERT_W / 2, sealY, 46, RED, 5);

  /* issued / awarded by */
  const footY = 866;
  ctx.strokeStyle = LINE;
  ctx.lineWidth = 1;
  ctx.beginPath();
  ctx.moveTo(180, footY - 30);
  ctx.lineTo(500, footY - 30);
  ctx.moveTo(CERT_W - 500, footY - 30);
  ctx.lineTo(CERT_W - 180, footY - 30);
  ctx.stroke();

  ctx.fillStyle = FAINT;
  ctx.font = `500 12px ${MONO}`;
  ctx.fillText('ISSUED', 340, footY);
  ctx.fillText('AWARDED BY', CERT_W - 340, footY);

  ctx.fillStyle = INK;
  ctx.font = `500 18px ${SANS}`;
  ctx.fillText(fields.date, 340, footY + 28);
  ctx.fillText('DEMLX', CERT_W - 340, footY + 28);

}

/** Waits for the display fonts, so the canvas never draws in a fallback. */
export async function fontsReady(): Promise<void> {
  try {
    await document.fonts.ready;
  } catch {
    /* older browsers: draw with whatever is loaded */
  }
}

/** Saves the certificate as a PNG at print resolution. */
export function downloadCertificate(fields: CertificateFields, filename: string): void {
  const canvas = document.createElement('canvas');
  drawCertificate(canvas, fields, 2);
  const url = canvas.toDataURL('image/png');
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  document.body.append(a);
  a.click();
  a.remove();
}
