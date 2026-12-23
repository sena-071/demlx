import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { Icon } from '@/components/ui/Icon';
import { usePlansCopy } from '@/data/plans';
import { useLocale } from '@/hooks/useLocale';
import { usePageTitle } from '@/hooks/usePageTitle';

/* The page a certificate's QR code opens: /verify/<certificate id>.
   It asks the API (GET /api/v1/certificates/:id, no sign-in needed; see
   the API contract) and shows only what that answer says:
   - found: the certificate's name, subject, date and ID, with what a
     certificate of participation does and does not mean;
   - not found (404, or an ID the API rejects): nothing is claimed;
   - no API on this site, or no usable answer: it says it cannot check.
   /verify/sample is the sample sheet's code: it says it is a sample. */

interface Found { id: string; name: string; track: string; issued: string | number }

type State =
  | { kind: 'checking' }
  | { kind: 'found'; cert: Found }
  | { kind: 'missing' }
  | { kind: 'unavailable' }
  | { kind: 'sample' };

function isFound(body: unknown): body is Found & { type: string } {
  if (!body || typeof body !== 'object') return false;
  const b = body as Record<string, unknown>;
  return typeof b.id === 'string' && typeof b.name === 'string' && typeof b.track === 'string'
    && (typeof b.issued === 'string' || typeof b.issued === 'number') && b.type === 'participation';
}

export default function Verify() {
  const { id = '' } = useParams();
  const v = usePlansCopy().verify;
  const lang = useLocale();
  usePageTitle(v.title);
  const isSample = id === 'sample';
  const [checked, setState] = useState<State>({ kind: 'checking' });
  const state: State = isSample ? { kind: 'sample' } : checked;

  useEffect(() => {
    if (isSample) return;
    let live = true;
    setState({ kind: 'checking' });
    (async () => {
      let next: State = { kind: 'unavailable' };
      try {
        const r = await fetch(`/api/v1/certificates/${encodeURIComponent(id)}`, {
          credentials: 'same-origin', headers: { Accept: 'application/json' },
        });
        // a site without the API answers with its own page, not JSON
        if ((r.headers.get('content-type') ?? '').includes('application/json')) {
          if (r.status === 404 || r.status === 400) next = { kind: 'missing' };
          else if (r.ok) {
            const body: unknown = await r.json();
            if (isFound(body)) next = { kind: 'found', cert: body };
          }
        }
      } catch {
        /* offline or blocked: say it cannot check, claim nothing */
      }
      if (live) setState(next);
    })();
    return () => { live = false; };
  }, [id, isSample]);

  const date = (issued: string | number) => {
    const d = new Date(issued);
    return Number.isNaN(d.getTime()) ? String(issued) : new Intl.DateTimeFormat(lang, { dateStyle: 'long' }).format(d);
  };

  return (
    <div className="wrap verify">
      <header className="section-head verify-head">
        <h1>{v.title}</h1>
        <p className="lead">{v.lead}</p>
      </header>

      <div className="verify-result" role="status" aria-live="polite">
        <h2 className="sr-only">{v.result}</h2>
        {state.kind === 'checking' ? <p className="verify-note">{v.checking}</p> : null}

        {state.kind === 'found' ? (
          <article className="verify-card">
            <p className="verify-ok"><Icon name="ok" />{v.found}</p>
            <h3>{v.kind}</h3>
            <dl>
              <div><dt>{v.name}</dt><dd>{state.cert.name}</dd></div>
              <div><dt>{v.subject}</dt><dd>{state.cert.track}</dd></div>
              <div><dt>{v.issued}</dt><dd>{date(state.cert.issued)}</dd></div>
              <div><dt>{v.id}</dt><dd><bdi className="verify-id">{state.cert.id}</bdi></dd></div>
            </dl>
            <p className="verify-meaning">{v.meaning}</p>
          </article>
        ) : null}

        {state.kind === 'missing' ? <p className="verify-note">{v.missing}</p> : null}
        {state.kind === 'unavailable' ? <p className="verify-note">{v.unavailable}</p> : null}
        {state.kind === 'sample' ? <p className="verify-note">{v.sample}</p> : null}
      </div>

      <p className="verify-home"><Link to="/">{v.home}</Link></p>
    </div>
  );
}
