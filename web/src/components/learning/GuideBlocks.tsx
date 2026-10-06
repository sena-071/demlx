import { Fragment } from 'react';
import { Icon } from '@/components/ui/Icon';
import { CodeBlock } from './CodeBlock';
import { SetupBlock } from './SetupBlock';
import type { LessonBlock } from '@/types';

/**
 * The guide renders the same block vocabulary as a lesson, minus anything
 * that records progress. A lesson's `practice` block becomes a plain
 * `steps` checklist here: same instructions, nothing to mark done.
 */
function Block({ block }: { block: LessonBlock }) {
  switch (block.type) {
    case 'heading':
      return <h4>{block.text}</h4>;

    case 'paragraph':
      return <p>{block.text}</p>;

    case 'list':
      return <ul>{(block.items ?? []).map((item, i) => <li key={i}>{item}</li>)}</ul>;

    case 'code':
      return <CodeBlock code={block.code ?? ''} lang={block.lang ?? 'text'} />;

    case 'setup':
      return <SetupBlock block={block} />;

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

    case 'steps':
      return (
        <section className="steps">
          <div className="steps-head">
            <span className="steps-where"><Icon name="terminal" />on your machine</span>
            <h5>{block.title ?? 'Try it'}</h5>
          </div>
          {block.text ? <p className="steps-task">{block.text}</p> : null}
          <ol className="steps-list">
            {(block.items ?? []).map((step, i) => <li key={i}>{step}</li>)}
          </ol>
          {block.result ? (
            <p className="steps-result"><b>You know it worked when</b> {block.result}</p>
          ) : null}
          {block.hint ? (
            <details className="reveal-box">
              <summary><span className="caret"><Icon name="chevronR" /></span>If it does not work</summary>
              <div className="rb"><p className="small">{block.hint}</p></div>
            </details>
          ) : null}
        </section>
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
        <table className="ltable">
          {head.length ? <thead><tr>{head.map((h, i) => <th key={i}>{h}</th>)}</tr></thead> : null}
          <tbody>
            {rows.map((row, i) => (
              <tr key={i}>{row.map((cell, j) => <td key={j}>{cell}</td>)}</tr>
            ))}
          </tbody>
        </table>
      );
    }

    default:
      return block.text ? <p>{block.text}</p> : null;
  }
}

export function GuideBlocks({ blocks }: { blocks: LessonBlock[] }) {
  return (
    <>
      {blocks.map((block, i) => <Fragment key={i}><Block block={block} /></Fragment>)}
    </>
  );
}
