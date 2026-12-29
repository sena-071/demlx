import { useState } from 'react';
import { Icon } from '@/components/ui/Icon';
import { highlight } from '@/lib/highlight';
import { useToast } from '@/app/ToastProvider';

/**
 * A code sample with its language (or file name) and a copy button. The
 * markup is generated from escaped source by highlight(), never from user
 * input. `result` is the output the code was verified to print when the
 * content was built, shown under it so the learner can compare.
 */
export function CodeBlock({ code, lang = 'text', copy = true, result, title }: {
  code: string;
  lang?: string;
  copy?: boolean;
  result?: string;
  /** a file path, shown in place of the language */
  title?: string;
}) {
  const [copied, setCopied] = useState(false);
  const toast = useToast();

  const onCopy = async () => {
    let ok = false;
    try {
      await navigator.clipboard.writeText(code.replace(/\n$/, ''));
      ok = true;
    } catch {
      ok = false;
    }
    if (ok) {
      setCopied(true);
      toast('Copied to clipboard');
      window.setTimeout(() => setCopied(false), 1800);
    } else {
      toast('Copy is blocked here. Select the code instead.', 'info');
    }
  };

  return (
    <div className={`code${result ? ' has-output' : ''}`}>
      <div className="code-bar">
        <span className={title ? 'code-file' : undefined}>{title ?? lang}</span>
        {copy ? (
          <button
            className={`code-copy${copied ? ' done' : ''}`}
            type="button"
            aria-label="Copy code"
            onClick={onCopy}
          >
            <Icon name="copy" />
            <span className="lbl">{copied ? 'Copied' : 'Copy'}</span>
          </button>
        ) : null}
      </div>
      <pre><code dangerouslySetInnerHTML={{ __html: highlight(code, lang) }} /></pre>
      {result ? (
        <div className="code-out">
          <span className="code-out-label">Output</span>
          <pre>{result}</pre>
        </div>
      ) : null}
    </div>
  );
}
