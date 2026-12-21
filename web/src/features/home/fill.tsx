import type { ReactNode } from 'react';

/**
 * Drops English course and lesson titles into a translated sentence:
 * fill('From {lesson}', { lesson: 'Your First SELECT Query' }). Each title
 * is isolated and marked English, so it reads correctly inside Arabic and
 * a translation tool leaves it alone.
 */
export function fill(sentence: string, values: object): ReactNode {
  const titles = values as Record<string, string>;
  return sentence.split(/(\{\w+\})/).map((part, i) => {
    const title = titles[part.slice(1, -1)];
    return part.startsWith('{') && title
      ? <bdi key={i} lang="en" translate="no" className="lp-title">{title}</bdi>
      : part;
  });
}
