import { useEffect, useMemo, useRef, useState } from 'react';
import { Badge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
import { Card } from '@/components/ui/Card';
import { CertificateGlyph } from '@/components/ui/CertificateGlyph';
import { Icon } from '@/components/ui/Icon';
import { TRACKS } from '@/data/tracks';
import { useToast } from '@/app/ToastProvider';
import { useProgress } from '@/hooks/useProgress';
import { fullDate } from '@/lib/format';
import {
  drawCertificate, downloadCertificate, downloadCertificatePdf, fontsReady,
  type CertificateDesign, type CertificateFields,
} from '@/lib/certificate';
import { flattenCurriculum } from '@/services/content';
import { trackProgress } from '@/services/progress';
import type { ContentLibrary } from '@/types';

/** Counts what a track actually contained, for the line on the certificate. */
function trackSummary(library: ContentLibrary, trackName: string): string {
  const courses = Object.values(library.courses).filter(c => c.stage === trackName);
  let lessons = 0;
  let quizzes = 0;
  courses.forEach(course => {
    flattenCurriculum(library.curricula[course.id] ?? []).forEach(item => {
      if (item.type === 'quiz') quizzes += 1;
      else lessons += 1;
    });
  });
  const plural = (n: number, one: string, many: string) => `${n} ${n === 1 ? one : many}`;
  return [
    plural(courses.length, 'course', 'courses'),
    plural(lessons, 'lesson', 'lessons'),
    plural(quizzes, 'quiz', 'quizzes'),
  ].join(' · ');
}

/** The certificate itself, drawn on a canvas so the export matches it. */
function CertificateSheet({ fields, design, label }: { fields: CertificateFields; design: CertificateDesign; label: string }) {
  const ref = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    let live = true;
    const paint = () => {
      if (live && ref.current) drawCertificate(ref.current, fields, 2, design);
    };
    paint();
    fontsReady().then(paint).catch(() => undefined);
    return () => { live = false; };
  }, [fields, design]);

  return (
    <div className="cert-sheet">
      <canvas className="cert-canvas" ref={ref} role="img" aria-label={label} />
    </div>
  );
}

/* The two designs, side by side, as samples: what a Free learner's
   certificate looks like and what Pro and Referral Pro learners get. Same
   title, same words, same verification; the sheets are marked as samples
   and their code opens /verify/sample, which says so. */
function CertificateDesigns({ library }: { library: ContentLibrary }) {
  const summary = useMemo(() => trackSummary(library, TRACKS[0].name), [library]);
  const sample: CertificateFields = useMemo(() => ({
    name: 'Your name',
    subject: `${TRACKS[0].name} track`,
    summary,
    date: fullDate(new Date().toISOString()),
    id: 'sample',
    verifyUrl: new URL(`${import.meta.env.BASE_URL}verify/sample`, window.location.origin).href,
    sample: true,
  }), [summary]);

  return (
    <section className="cert-designs" aria-labelledby="cert-designs-head">
      <div className="cert-designs-head">
        <h2 id="cert-designs-head">Two designs, one certificate</h2>
        <p className="small muted">
          Every DEMLX certificate is a Certificate of Participation, with the same wording and the same
          verification. Pro and Referral Pro learners get the premium design; the difference is only in the look.
        </p>
      </div>
      <div className="cert-designs-row">
        <figure>
          <CertificateSheet fields={sample} design="standard" label="Sample of the standard certificate design" />
          <figcaption><b>Standard</b><span>Free plan</span></figcaption>
        </figure>
        <figure>
          <CertificateSheet fields={sample} design="premium" label="Sample of the premium certificate design" />
          <figcaption><b>Premium</b><span>DEMLX Pro and Referral Pro</span></figcaption>
        </figure>
      </div>
    </section>
  );
}

function TrackCertificate({ library, trackName, learner, onName }: {
  library: ContentLibrary;
  trackName: string;
  learner: string;
  onName: (value: string) => void;
}) {
  const profile = useProgress();
  const toast = useToast();
  const t = trackProgress(profile, library, trackName);
  const earned = t.count > 0 && t.complete === t.count;

  /* The canvas repaints whenever this object's identity changes, and a
     plain literal is a new object on every render - with a fresh
     new Date() inside it, so it could never be compared equal either.
     Held steady, the certificate is drawn when something on it actually
     changes: the name as it is typed, or the track's contents. */
  const issued = useMemo(() => fullDate(new Date().toISOString()), []);
  const summary = useMemo(() => trackSummary(library, trackName), [library, trackName]);
  /* The ID, the verification link and the design come from the API's
     record of the certificate (GET /certificates, and the proposed
     `design` field in web/docs/plans-handoff.md). This build has no such
     record, so the sheet shows no ID and no code - it says they are added
     when DEMLX issues it - and keeps the standard design. */
  const design: CertificateDesign = 'standard';
  const fields: CertificateFields = useMemo(() => ({
    name: learner.trim() || 'Your name',
    subject: `${trackName} track`,
    summary,
    date: issued,
    id: null,
    verifyUrl: null,
  }), [learner, trackName, summary, issued]);
  const file = `demlx-${trackName.toLowerCase().replace(/\s+/g, '-')}-certificate`;

  const print = () => {
    document.body.dataset.printing = 'on';
    window.addEventListener('afterprint', () => { delete document.body.dataset.printing; }, { once: true });
    window.print();
  };

  return (
    <Card className={`cert-card${earned ? ' is-earned' : ''}`} padded={false}>
      <div className="cert-head">
        <h3>{trackName}</h3>
        {earned ? <Badge tone="done">Earned</Badge> : null}
      </div>

      {earned ? (
        <>
          <div className="cert-stage">
            <CertificateSheet
              fields={fields}
              design={design}
              label={`Certificate of participation for the ${trackName} track, issued to ${fields.name}`}
            />
          </div>
          <div className="cert-foot">
            <label className="field cert-name">
              <span className="label">Name on the certificate</span>
              <input
                className="input"
                type="text"
                maxLength={40}
                value={learner}
                placeholder="Your name"
                onChange={e => onName(e.target.value)}
              />
            </label>
            <div className="row" style={{ gap: 10 }}>
              <Button size="sm" variant="quiet" onClick={print}>
                <Icon name="fileLines" />Print
              </Button>
              <Button
                size="sm"
                variant="quiet"
                onClick={() => {
                  downloadCertificate(fields, `${file}.png`, design);
                  toast('Certificate downloaded');
                }}
              >
                <Icon name="upload" />Download PNG
              </Button>
              <Button
                size="sm"
                onClick={() => {
                  downloadCertificatePdf(fields, `${file}.pdf`, design)
                    .then(() => toast('Certificate downloaded'))
                    .catch(() => toast('The PDF could not be made. Try the PNG or Print instead.'));
                }}
              >
                <Icon name="fileLines" />Download PDF
              </Button>
            </div>
          </div>
        </>
      ) : (
        <div className="cert-waiting">
          <span className="cert-mark"><CertificateGlyph /></span>
          <b>Not available yet</b>
          <p className="small muted">Complete the track to earn it.</p>
        </div>
      )}
    </Card>
  );
}

/**
 * Participation certificates, one per track. The design is on show from
 * the first day so nobody has to wonder what they are working towards.
 */
export function CertificatesPanel({ library }: { library: ContentLibrary }) {
  const profile = useProgress();
  const [name, setName] = useState(profile.name);

  useEffect(() => { setName(profile.name); }, [profile.name]);

  return (
    <>
    <CertificateDesigns library={library} />
    <div className="cert-list">
      {TRACKS.map(track => (
        <TrackCertificate
          key={track.id}
          library={library}
          trackName={track.name}
          learner={name}
          onName={setName}
        />
      ))}
    </div>
    </>
  );
}
