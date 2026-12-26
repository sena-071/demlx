import { useEffect, useState } from 'react';
import { GOOGLE_AUTH, googleAvailable } from '@/services/auth';

/**
 * Can the Google button be used? null while the server is being asked
 * (the button waits, and no "not available" note flashes up), then true
 * or false. A build without Google, like the static preview, knows at once.
 */
export function useGoogleAvailable(): boolean | null {
  const [on, setOn] = useState<boolean | null>(GOOGLE_AUTH ? null : false);
  useEffect(() => {
    if (!GOOGLE_AUTH) return;
    let live = true;
    void googleAvailable().then(v => { if (live) setOn(v); });
    return () => { live = false; };
  }, []);
  return on;
}
