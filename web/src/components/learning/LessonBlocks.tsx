import { Fragment } from 'react';
import { Icon } from '@/components/ui/Icon';
import { staticUrl } from '@/services/api';
import { CodeBlock } from './CodeBlock';
import { ExerciseBlock } from './ExerciseBlock';
import { PracticeBlock } from './PracticeBlock';
import { SetupBlock } from './SetupBlock';
import type { LessonBlock } from '@/types';

/** One content block from the course library. */
function Block({ block, lessonId }: { block: LessonBlock; lessonId: string }) {
  switch (block.type) {
    case 'heading':
      return <h2>{block.text}</h2>;

    case 'paragraph':
      return <p>{block.text}</p>;

    case 'list':
      return <ul>{(block.items ?? []).map((item, i) => <li key={i}>{item}</li>)}</ul>;

    case 'code':
      return <CodeBlock code={block.code ?? ''} lang={block.lang ?? 'text'} result={block.result} />;

    case 'tip':
      return (
        <div className="callout tip">
          <Icon name="spark" />
          <div><p>{block.text}</p></div>
        </div>
      );

    case 'warning':
      return (
        <div className="callout warn">
          <Icon name="alert" />
          <div><p>{block.text}</p></div>
        </div>
      );

    case 'summary': {
      const items = block.items ?? (block.text ? [block.text] : []);
      return (
        <div className="summary-box">
          <b>In short</b>
          {items.length > 1
            ? <ul>{items.map((item, i) => <li key={i}>{item}</li>)}</ul>
            : <p>{items[0] ?? ''}</p>}
        </div>
      );
    }

    case 'table': {
      const head = block.headers ?? block.head ?? [];
      const rows = block.rows ?? [];
      return (
        <div className="table-wrap" role="region" tabIndex={0}
          aria-label={head.length ? `Table: ${head.join(', ')}` : 'Table'}>
        <table className="ltable">
          {head.length ? (
            <thead><tr>{head.map((h, i) => <th key={i}>{h}</th>)}</tr></thead>
          ) : null}
          <tbody>
            {rows.map((row, i) => (
              <tr key={i}>{row.map((cell, j) => <td key={j}>{cell}</td>)}</tr>
            ))}
          </tbody>
        </table>
        </div>
      );
    }

    case 'formula':
      /* MathML is generated from the course's own LaTeX at build time, never from user input */
      return (
        <figure className="formula">
          <div className="formula-math" dangerouslySetInnerHTML={{ __html: block.mathml ?? '' }} />
          {block.where?.length ? (
            <dl className="formula-where">
              {block.where.map(([symbol, meaning], i) => (
                <div key={i}>
                  <dt dangerouslySetInnerHTML={{ __html: symbol }} />
                  <dd>{meaning}</dd>
                </div>
              ))}
            </dl>
          ) : null}
        </figure>
      );

    case 'figure':
      return (
        <figure className="lfigure">
          <img src={staticUrl(block.src ?? '')} alt={block.alt ?? ''} loading="lazy" decoding="async" />
          {block.caption ? <figcaption>{block.caption}</figcaption> : null}
        </figure>
      );

    case 'exercise':
      return <ExerciseBlock exercise={block} lessonId={lessonId} />;

    case 'practice':
      return <PracticeBlock block={block} lessonId={lessonId} />;

    case 'setup':
      return <SetupBlock block={block} />;

    default:
      return block.text ? <p>{block.text}</p> : null;
  }
}

export function LessonBlocks({ blocks, lessonId }: { blocks: LessonBlock[]; lessonId: string }) {
  return (
    <>
      {blocks.map((block, i) => (
        <Fragment key={i}><Block block={block} lessonId={lessonId} /></Fragment>
      ))}
    </>
  );
}
