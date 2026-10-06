import { useState } from 'react';
import { Badge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
import { Icon } from '@/components/ui/Icon';
import { CodeBlock } from './CodeBlock';
import { useToast } from '@/app/ToastProvider';
import { progress } from '@/services/progress';
import { useProgress } from '@/hooks/useProgress';
import type { LessonBlock } from '@/types';

/**
 * Work the learner does on their own machine, in VS Code rather than
 * in the box on this page. Nothing here can be checked from
 * the browser, so it is deliberate about that: it states what to build,
 * how to know it worked, and only marks itself done when the learner says
 * so. No XP — XP is for work the product can actually verify.
 */
export function PracticeBlock({ block, lessonId }: { block: LessonBlock; lessonId: string }) {
  const key = `${lessonId}:practice:${block.id ?? block.title ?? 'task'}`;
  const profile = useProgress();
  const toast = useToast();
  const done = Boolean(profile.exercises[key]);
  const [open, setOpen] = useState(false);

  const steps = block.items ?? [];

  return (
    <section className={`practice${done ? ' is-done' : ''}`}>
      <div className="practice-head">
        <span className="practice-where">
          <Icon name="terminal" />
          on your machine
        </span>
        <h4>{block.title ?? 'Try it yourself'}</h4>
        {done ? <Badge tone="done"><Icon name="check" /> done</Badge> : null}
      </div>

      <div className="practice-body">
        {block.description ? <p className="body">{block.description}</p> : null}
        {block.instructions ? <p className="body practice-task">{block.instructions}</p> : null}

        {steps.length ? (
          <ol className="practice-steps">
            {steps.map((step, i) => <li key={i}>{step}</li>)}
          </ol>
        ) : null}

        {block.starter_code ? (
          <CodeBlock code={block.starter_code} lang={block.lang ?? 'python'} />
        ) : null}

        {block.expected_output ? (
          <div className="practice-expect">
            <b>You know it worked when</b>
            <p>{block.expected_output}</p>
          </div>
        ) : null}

        <div className="actions">
          <Button
            size="sm"
            variant={done ? 'quiet' : 'primary'}
            onClick={() => {
              if (done) return;
              progress.completeExercise(key, false);
              toast('Marked done — nice work');
            }}
          >
            {done ? <>Done <Icon name="check" /></> : 'I did this'}
          </Button>

          {block.hint ? (
            <Button size="sm" variant="ghost" onClick={() => setOpen(v => !v)}>
              {open ? 'Hide help' : 'Stuck?'}
            </Button>
          ) : null}
        </div>

        {open && block.hint ? <p className="small muted practice-hint">{block.hint}</p> : null}
      </div>
    </section>
  );
}
