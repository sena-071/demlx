import { useEffect, useMemo, useRef, useState } from 'react';
import { Badge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
import { Card } from '@/components/ui/Card';
import { CertificateGlyph } from '@/components/ui/CertificateGlyph';
import { Icon } from '@/components/ui/Icon';
import { CERTIFIED_TRACKS, TRACKS } from '@/data/tracks';
import { useToast } from '@/app/ToastProvider';
import { useProgress } from '@/hooks/useProgress';
import { fullDate } from '@/lib/format';
import {
  drawCertificate, downloadCertificate, downloadCertificatePdf, fontsReady,
  type CertificateFields,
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
function CertificateSheet({ fields, label }: { fields: CertificateFields; label: string }) {
  const ref = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    let live = true;
    const paint = () => {
      if (live && ref.current) drawCertificate(ref.current, fields, 2);
    };
    paint();
    fontsReady().then(paint).catch(() => undefined);
    return () => { live = false; };
  }, [fields]);

  return (
    <div className="cert-sheet">
      <canvas className="cert-canvas" ref={ref} role="img" aria-label={label} />
    </div>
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
  /* The ID and the verification link come from the API's record of the
     certificate (GET /certificates). This build has no such record, so the
     sheet shows no ID and no code: it says they are added when DEMLX
     issues it. Every eligible learner gets the same design. */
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
                  downloadCertificate(fields, `${file}.png`);
                  toast('Certificate downloaded');
                }}
              >
                <Icon name="upload" />Download PNG
              </Button>
              <Button
                size="sm"
                onClick={() => {
                  downloadCertificatePdf(fields, `${file}.pdf`)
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
 * Participation certificates, one per track, in the same design for every
 * learner. A track's certificate appears once the track is complete.
 */
export function CertificatesPanel({ library }: { library: ContentLibrary }) {
  const profile = useProgress();
  const [name, setName] = useState(profile.name);

  useEffect(() => { setName(profile.name); }, [profile.name]);

  return (
    <>
    {/* heard, not seen: the tab already names the panel, and each track's
        card below is an h3 under this */}
    <h2 className="sr-only">Certificates of participation</h2>
    <div className="cert-list">
      {CERTIFIED_TRACKS.map(track => (
        <TrackCertificate
          key={track.id}
          library={library}
          trackName={track.name}
          learner={name}
          onName={setName}
        />
      ))}
    </div>
    {TRACKS.filter(t => !t.certificate).map(track => (
      <p className="cert-later" key={track.id}>
        The {track.name} track does not issue a certificate yet. Your progress in it is still recorded
        and counts towards your XP.
      </p>
    ))}
    </>
  );
}
