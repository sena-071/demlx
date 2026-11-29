import { useSyncExternalStore } from 'react';
import { BrandMark } from '@/components/ui/BrandMark';
import { usePreferences } from '@/hooks/usePreferences';
import { preferences } from '@/services/preferences';
import { push, pushStore } from '@/services/push';

const usePush = () => useSyncExternalStore(pushStore.subscribe, pushStore.get, pushStore.get);

/**
 * The opt-in that sits at the head of the list, and takes itself away
 * once it has an answer.
 *
 * The copy says only what the browser can actually do from here: raise
 * an alert while DEMLX is open. Anything about reaching the learner
 * with the tab closed would be a promise this phase cannot keep.
 */
export function PushCard() {
  const state = usePush();
  const prefs = usePreferences();

  if (state !== 'default' || prefs.pushAsked) return null;

  return (
    <div className="pushcard">
      <span className="pushcard-glyph" aria-hidden="true"><BrandMark className="pushcard-mark" /></span>

      <div className="pushcard-copy">
        <b>Never miss an update</b>
        <p>
          Let your browser raise an alert when something lands here, so you do not
          have to keep the tab in view. It works while DEMLX is open.
        </p>
      </div>

      <div className="pushcard-acts">
        <button
          className="pushcard-yes"
          type="button"
          onClick={() => { void push.request(); preferences.set({ pushAsked: true }); }}
        >
          Enable notifications
        </button>
        <button
          className="pushcard-no"
          type="button"
          onClick={() => preferences.set({ pushAsked: true })}
        >
          Not now
        </button>
      </div>
    </div>
  );
}
