import { useState } from 'react';
import { Link } from 'react-router-dom';
import { Button, LinkButton } from '@/components/ui/Button';
import { Icon } from '@/components/ui/Icon';
import { ProgressBar } from '@/components/ui/Progress';
import { CodeBlock } from './CodeBlock';
import { TOOLS } from '@/data/guide';
import { useSetup } from '@/hooks/useSetup';
import { readyCount, setup } from '@/services/setup';
import type { ToolState } from '@/services/setup';
import type { Tool } from '@/data/guide';

/** Every state carries a word as well as a colour, never colour alone. */
const LABEL: Record<ToolState, string> = {
  unknown: 'Not checked',
  checking: 'Waiting on you',
  ready: 'Ready',
  missing: 'Missing',
};

const GLYPH: Record<ToolState, 'check' | 'close' | 'clock' | 'info'> = {
  unknown: 'info',
  checking: 'clock',
  ready: 'check',
  missing: 'close',
};

function Row({ tool, state, open, onOpen }: {
  tool: Tool;
  state: ToolState;
  open: boolean;
  onOpen: (id: string | null) => void;
}) {
  const panelId = `env-${tool.id}`;

  return (
    <li className={`env-row is-${state}`}>
      <button
        type="button"
        className="env-head"
        aria-expanded={open}
        aria-controls={panelId}
        onClick={() => {
          const next = open ? null : tool.id;
          onOpen(next);
          if (next && state === 'unknown') setup.mark(tool.id, 'checking');
        }}
      >
        <span className="env-name">
          <b>{tool.name}</b>
          <span className="env-why">{tool.why}</span>
        </span>

        <span className="env-status" data-state={state}>
          <Icon name={GLYPH[state]} />
          {LABEL[state]}
        </span>

        <span className="env-caret" aria-hidden="true"><Icon name="chevron" /></span>
      </button>

      <div className="env-panel" id={panelId} hidden={!open}>
        {tool.command ? (
          <>
            <p className="env-do">Run this, then tell us what happened.</p>
            <CodeBlock code={tool.command} lang="bash" />
          </>
        ) : (
          <p className="env-do">{tool.check}</p>
        )}

        <p className="env-expect"><b>You should see</b> {tool.expected}</p>

        <div className="env-answer">
          <Button
            size="sm"
            variant={state === 'ready' ? 'primary' : 'ghost'}
            onClick={() => { setup.mark(tool.id, 'ready'); onOpen(null); }}
          >
            <Icon name="check" /> That worked
          </Button>
          <Button
            size="sm"
            variant="quiet"
            onClick={() => setup.mark(tool.id, 'missing')}
          >
            It did not
          </Button>
          {state !== 'unknown' && state !== 'checking' ? (
            <Button size="sm" variant="link" onClick={() => setup.mark(tool.id, 'unknown')}>
              Clear
            </Button>
          ) : null}
        </div>

        {state === 'missing' ? (
          <p className="env-fix">
            <Icon name="alert" />
            <span>
              Not working yet — that is normal, and fixable.{' '}
              <a href="#install">Go back to installing {tool.name}</a>.
            </span>
          </p>
        ) : null}
      </div>
    </li>
  );
}

/**
 * The setup check. The browser cannot see the learner's machine, so this
 * does not pretend to probe it: it gives the command, says what a working
 * install looks like, and records the learner's own answer. The state
 * machine is real and persisted; only the sensor is human.
 */
export function EnvironmentCheck() {
  const state = useSetup();
  const [open, setOpen] = useState<string | null>(null);

  const ids = TOOLS.map(tool => tool.id);
  const ready = readyCount(state, ids);
  const missing = ids.filter(id => state[id] === 'missing');
  const allReady = ready === ids.length;

  return (
    <section className="env" aria-labelledby="env-title">
      <header className="env-head-row">
        <div>
          <h3 id="env-title">Environment check</h3>
          <p className="env-note">
            Your browser cannot look at your computer, so this one is yours to confirm. Run each
            command and say what happened — your answers are kept on this device.
          </p>
        </div>

        <div className="env-meter">
          <div className="row-between">
            <span className="spec">setup progress</span>
            <b>{ready} of {ids.length} ready</b>
          </div>
          <ProgressBar className="mt-s" value={ready / ids.length} />
        </div>
      </header>

      <ul className="env-list">
        {TOOLS.map(tool => (
          <Row
            key={tool.id}
            tool={tool}
            state={state[tool.id] ?? 'unknown'}
            open={open === tool.id}
            onOpen={setOpen}
          />
        ))}
      </ul>

      <footer className={`env-foot${allReady ? ' is-done' : ''}`}>
        {allReady ? (
          <>
            <p className="env-verdict">
              <Icon name="check" />
              Your environment is ready.
            </p>
            <LinkButton to="/path">Start learning <Icon name="arrow" className="arr" /></LinkButton>
          </>
        ) : (
          <>
            <p className="env-verdict">
              {missing.length
                ? `${missing.length} to sort out. Nothing here is permanent — fix it and check again.`
                : `${ids.length - ready} still to check.`}
            </p>
            <Link className="btn btn-link" to="/path">Skip for now and go to the path</Link>
          </>
        )}

        {ready > 0 ? (
          <Button
            size="sm"
            variant="link"
            className="env-reset"
            onClick={() => { setup.reset(); setOpen(null); }}
          >
            Reset the check
          </Button>
        ) : null}
      </footer>
    </section>
  );
}
