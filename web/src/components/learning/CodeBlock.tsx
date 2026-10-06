import { useState } from 'react';
import { Icon } from '@/components/ui/Icon';
import { highlight } from '@/lib/highlight';
import { useToast } from '@/app/ToastProvider';

/**
 * A code sample with its language and a copy button. The markup is
 * generated from escaped source by highlight(), never from user input.
 */
export function CodeBlock({ code, lang = 'text', copy = true }: {
  code: string;
  lang?: string;
  copy?: boolean;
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
    <div className="code">
      <div className="code-bar">
        <span>{lang}</span>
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
    </div>
  );
}
