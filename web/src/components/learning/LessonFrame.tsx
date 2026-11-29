import { Icon } from '@/components/ui/Icon';
import { resolveCitation } from '@/services/content';
import type { ContentLibrary, Lesson } from '@/types';

/**
 * What a lesson promises before it starts, and what it rests on after it
 * ends. Both are optional: lessons written before the curriculum brief
 * have neither, and simply render nothing.
 */
export function LessonIntro({ lesson }: { lesson: Lesson }) {
  const objectives = lesson.objectives ?? [];
  const prerequisites = lesson.prerequisites ?? [];
  if (!objectives.length && !prerequisites.length) return null;

  return (
    <div className="lesson-intro">
      {objectives.length ? (
        <section className="lint">
          <h2><Icon name="target" />By the end of this lesson</h2>
          <ul>{objectives.map((o, i) => <li key={i}>{o}</li>)}</ul>
        </section>
      ) : null}

      {prerequisites.length ? (
        <section className="lint lint-pre">
          <h2><Icon name="back" />Before you start</h2>
          <ul>{prerequisites.map((p, i) => <li key={i}>{p}</li>)}</ul>
        </section>
      ) : null}
    </div>
  );
}

/**
 * The sources behind the lesson.
 *
 * A citation that does not resolve to the registry is NOT rendered as a
 * link — it is shown as unverified. Silently dropping it would hide the
 * problem; dressing it up as a source would be the exact dishonesty the
 * registry exists to prevent.
 */
export function LessonSources({ lesson, library }: { lesson: Lesson; library: ContentLibrary }) {
  const refs = lesson.references ?? [];
  if (!refs.length) return null;

  return (
    <section className="lesson-srcs">
      <h2><Icon name="resources" />Sources</h2>
      <ol>
        {refs.map((ref, i) => {
          const src = resolveCitation(library, ref);
          if (!src) {
            return (
              <li className="src-bad" key={i}>
                <b>Unverified reference</b>
                <span>“{ref.sourceId}” is not in the source registry, so it is not shown as a source.</span>
              </li>
            );
          }
          return (
            <li key={i}>
              <a href={src.url} target="_blank" rel="noopener noreferrer">
                {src.title}<Icon name="external" />
              </a>
              <span className="src-org">{src.org}</span>
              {ref.locator ? <span className="src-loc">{ref.locator}</span> : null}
              <span className={`src-kind k-${src.kind}`}>{src.kind}</span>
            </li>
          );
        })}
      </ol>
    </section>
  );
}
