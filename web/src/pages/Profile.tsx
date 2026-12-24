import { useEffect, useState } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { ErrorState } from '@/components/ui/ErrorState';
import { Icon } from '@/components/ui/Icon';
import { PageLoading } from '@/components/ui/Skeleton';
import { Tabs } from '@/components/ui/Tabs';
import { AccountPanel } from '@/features/profile/AccountPanel';
import { AchievementsPanel } from '@/features/profile/AchievementsPanel';
import { CertificatesPanel } from '@/features/profile/CertificatesPanel';
import { ProgressPanel } from '@/features/profile/ProgressPanel';
import { SettingsPanel } from '@/features/profile/SettingsPanel';
import { useToast } from '@/app/ToastProvider';
import { useContent } from '@/hooks/useContent';
import { usePageTitle } from '@/hooks/usePageTitle';
import { useProgress } from '@/hooks/useProgress';
import { tierOf } from '@/services/progress';
import { session } from '@/services/session';
import { initials, monthYear } from '@/lib/format';

const TAB_IDS = ['progress', 'achievements', 'certificates', 'account', 'settings'] as const;
type TabId = (typeof TAB_IDS)[number];

/** My space: progress, achievements, certificates, account and settings. */
export default function Profile() {
  usePageTitle('My Space');
  const { library, loading, error } = useContent();
  const profile = useProgress();
  const toast = useToast();
  const navigate = useNavigate();
  const location = useLocation();

  const fromHash = location.hash.replace('#', '') as TabId;
  const [active, setActive] = useState<TabId>(
    TAB_IDS.includes(fromHash) ? fromHash : 'progress',
  );

  /* a link may point straight at a tab, e.g. /profile#settings */
  useEffect(() => {
    const wanted = location.hash.replace('#', '') as TabId;
    if (TAB_IDS.includes(wanted)) setActive(wanted);
  }, [location.hash]);

  if (loading) return <PageLoading />;
  if (error || !library) return <ErrorState error={error ?? new Error('No content')} />;

  const tier = tierOf(profile);

  /* signed out only once the server has ended the session */
  const signOut = async () => {
    const r = await session.signOut();
    if (!r.ok) { toast('Still signed in: DEMLX could not be reached. Try again.', 'info'); return; }
    toast('Signed out');
    window.setTimeout(() => navigate('/'), 450);
  };

  return (
    <div className="wrap">
      <header className="page-head">
        <div className="profile-banner">
        <div className="profile-head">
          {/* the ring around the avatar is the way to the next tier */}
          <span className="avatar-ring" style={{ ['--p' as string]: String(tier.fill) }} aria-hidden="true">
            <span className="avatar avatar-lg">
              {profile.avatar ? <img src={profile.avatar} alt="" /> : initials(profile.name)}
            </span>
          </span>

          <div style={{ minWidth: 0 }}>
            <h1>{profile.name}</h1>
            <div className="spec-row mt-s">
              <span className="tier">{tier.current.name}</span>
              <span className="spec">joined {monthYear(profile.joined)}</span>
            </div>
            {profile.bio.trim() ? (
              <p className="pf-bio">{profile.bio.trim()}</p>
            ) : (
              <p className="pf-bio unwritten">
                No bio yet. <a className="btn btn-link" href="#account">Add one in Account</a>
              </p>
            )}
            <div className="tier-meter">
              <div className="tier-meter-bar"><i style={{ ['--p' as string]: String(tier.fill) }} /></div>
              <span className="spec">
                {tier.next ? `${tier.toNext} XP to ${tier.next.name}` : 'Top tier reached'}
              </span>
            </div>
          </div>

          {/* on phones the words are hidden (components.css), so the button carries its name */}
          <button className="signout" type="button" onClick={signOut} aria-label="Log out">
            <Icon name="logout" /><span>Log out</span>
          </button>
        </div>
        </div>
      </header>

      <Tabs
        label="Profile sections"
        active={active}
        onChange={id => setActive(id as TabId)}
        items={[
          {
            id: 'progress',
            label: 'Progress',
            panel: <ProgressPanel library={library} />,
          },
          {
            id: 'achievements',
            label: 'Achievements',
            panel: <AchievementsPanel profile={profile} tier={tier} />,
          },
          {
            id: 'certificates',
            label: 'Certificates',
            panel: <CertificatesPanel library={library} />,
          },
          {
            id: 'account',
            label: 'Account',
            panel: <AccountPanel library={library} />,
          },
          {
            id: 'settings',
            label: 'Settings',
            panel: <SettingsPanel />,
          },
        ]}
      />
    </div>
  );
}
