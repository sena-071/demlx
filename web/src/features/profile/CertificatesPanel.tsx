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
  drawCertificate, downloadCertificate, fontsReady,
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
function CertificateSheet({ fields }: { fields: CertificateFields }) {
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
      <canvas
        className="cert-canvas"
        ref={ref}
        role="img"
        aria-label={`Participation certificate for the ${fields.track} track, issued to ${fields.name}`}
      />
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
  const fields: CertificateFields = useMemo(() => ({
    name: learner.trim() || 'Your name',
    track: trackName,
    summary,
    date: issued,
  }), [learner, trackName, summary, issued]);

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
            <CertificateSheet fields={fields} />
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
                onClick={() => {
                  downloadCertificate(fields, `demlx-${trackName.toLowerCase().replace(/\s+/g, '-')}-certificate.png`);
                  toast('Certificate downloaded');
                }}
              >
                <Icon name="upload" />Download PNG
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
  );
}
