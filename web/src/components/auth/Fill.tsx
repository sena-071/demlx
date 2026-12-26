import { Fragment } from 'react';

/**
 * A sentence with {placeholders} filled by addresses or other left-to-
 * right values, each isolated (<bdi dir="ltr">) so an email address keeps
 * its order inside an Arabic sentence.
 */
export function Fill({ text, values }: { text: string; values: Record<string, string> }) {
  const parts = text.split(/\{(\w+)\}/g);
  return (
    <>
      {parts.map((part, i) => (i % 2 === 1 && part in values
        ? <bdi key={i} className="auth-addr" dir="ltr">{values[part]}</bdi>
        : <Fragment key={i}>{part}</Fragment>))}
    </>
  );
}
