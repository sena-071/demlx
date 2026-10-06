import { Icon } from '@/components/ui/Icon';
import { CodeBlock } from './CodeBlock';
import type { LessonBlock } from '@/types';

/**
 * An install step. Beginners lose more time to a broken environment than
 * to any concept in the course, so setup gets its own block: what to
 * install, where to get it, and the one command that proves it worked.
 */
export function SetupBlock({ block }: { block: LessonBlock }) {
  return (
    <section className="setup">
      <div className="setup-head">
        <span className="setup-glyph"><Icon name="download" /></span>
        <div>
          <span className="spec">install</span>
          <h4>{block.title ?? 'Set this up first'}</h4>
        </div>
      </div>

      {block.description ? <p className="body">{block.description}</p> : null}

      {block.items?.length ? (
        <ol className="setup-steps">
          {block.items.map((step, i) => <li key={i}>{step}</li>)}
        </ol>
      ) : null}

      {block.code ? (
        <div className="setup-verify">
          <span className="spec"><Icon name="terminal" />check it worked</span>
          <CodeBlock code={block.code} lang={block.lang ?? 'bash'} />
          {block.expected_output ? (
            <p className="spec setup-expect">you should see: {block.expected_output}</p>
          ) : null}
        </div>
      ) : null}

      {block.hint ? (
        <div className="callout warn">
          <Icon name="alert" />
          <div><p>{block.hint}</p></div>
        </div>
      ) : null}
    </section>
  );
}
