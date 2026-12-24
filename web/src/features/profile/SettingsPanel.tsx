import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Button } from '@/components/ui/Button';
import { Card } from '@/components/ui/Card';
import { Icon } from '@/components/ui/Icon';
import { Modal } from '@/components/ui/Modal';
import { Switch } from '@/components/ui/Switch';
import { useToast } from '@/app/ToastProvider';
import { usePreferences } from '@/hooks/usePreferences';
import { preferences } from '@/services/preferences';
import { progress } from '@/services/progress';
import { session } from '@/services/session';
import type { Preferences, Profile } from '@/types';

interface OptionRow {
  key: keyof Preferences;
  title: string;
  note: string;
}

const NOTIFICATIONS: OptionRow[] = [
  { key: 'notifyReleases', title: 'New lessons and courses', note: 'A short note when something new is published.' },
  { key: 'notifyEvents', title: 'Challenges and events', note: 'When a challenge opens or an event is scheduled.' },
  { key: 'notifyDigest', title: 'Weekly progress summary', note: 'Your XP, streak and what is next, every Monday.' },
];

const PRIVACY: OptionRow[] = [
  { key: 'showOnBoard', title: 'Show me on the leaderboard', note: 'Turn this off and your row is hidden from everyone else.' },
  { key: 'showBio', title: 'Show my bio publicly', note: 'Your bio appears next to your name on public pages.' },
];

/** Preferences for this account. Saved the moment they change. */
export function SettingsPanel() {
  const prefs = usePreferences();
  const toast = useToast();
  const navigate = useNavigate();
  const [confirmDelete, setConfirmDelete] = useState(false);

  const set = (key: keyof Preferences, value: boolean) => {
    preferences.set({ [key]: value });
    toast('Setting saved');
  };

  /** Reads back a file written by Export and restores what it holds. */
  const importData = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    event.target.value = '';
    if (!file) return;

    file.text()
      .then(text => {
        const payload = JSON.parse(text) as {
          profile?: Partial<Profile>;
          preferences?: Partial<Preferences>;
        };
        if (!payload.profile && !payload.preferences) throw new Error('nothing to restore');
        /* restore() guards the contents; set() would write them through */
        if (payload.profile) progress.restore(payload.profile);
        if (payload.preferences) preferences.restore(payload.preferences);
        toast('Progress restored');
      })
      .catch(() => toast('That file is not a DEMLX export.', 'info'));
  };

  const exportData = () => {
    const payload = {
      exported: new Date().toISOString(),
      account: session.get(),
      profile: progress.get(),
      preferences: preferences.get(),
    };
    const blob = new Blob([JSON.stringify(payload, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'demlx-account.json';
    document.body.append(a);
    a.click();
    a.remove();
    window.setTimeout(() => URL.revokeObjectURL(url), 1000);
    toast('Export downloaded');
  };

  /* "Account deleted" only once the server has deleted it. The server
     asks for a sign-in within the last five minutes first (403
     reauthenticate): then the learner signs in again and comes back here. */
  const deleteAccount = async () => {
    const r = await session.deleteAccount();
    setConfirmDelete(false);
    if (!r.ok) {
      if (r.problem.kind === 'reauth') {
        navigate(`/login?reauth=1&next=${encodeURIComponent('/profile#settings')}`);
        return;
      }
      toast('The account was not deleted: DEMLX could not be reached. Try again.', 'info');
      return;
    }
    toast('Account deleted');
    window.setTimeout(() => navigate('/'), 600);
  };

  const Option = ({ row }: { row: OptionRow }) => (
    <div className="opt">
      <div>
        <b>{row.title}</b>
        <p className="small muted">{row.note}</p>
      </div>
      <Switch checked={Boolean(prefs[row.key])} onChange={v => set(row.key, v)} label={row.title} />
    </div>
  );

  return (
    <>
      <div className="set-grid">
        <Card>
          <h3>Notifications</h3>
          <p className="small muted mt-s">
            What reaches your bell. Email goes out for the same choices once sending is switched on.
          </p>
          {NOTIFICATIONS.map(row => <Option key={row.key} row={row} />)}
        </Card>

        <Card>
          <h3>Privacy</h3>
          <p className="small muted mt-s">What other learners can see.</p>
          {PRIVACY.map(row => <Option key={row.key} row={row} />)}
        </Card>

        <Card className="set-wide">
          <h3>Your data</h3>
          <p className="small muted mt-s">Progress is stored in this browser during the preview.</p>

          <div className="opt">
            <div>
              <b>Export my data</b>
              <p className="small muted">Download everything DEMLX holds for this account as JSON.</p>
            </div>
            <Button size="sm" variant="quiet" onClick={exportData}><Icon name="upload" />Export</Button>
          </div>

          <div className="opt">
            <div>
              <b>Restore from a file</b>
              <p className="small muted">Load a file you exported earlier and put that progress back.</p>
            </div>
            <label className="btn btn-quiet btn-sm">
              <Icon name="refresh" />Restore
              <input
                className="sr"
                type="file"
                accept="application/json,.json"
                onChange={importData}
              />
            </label>
          </div>

          <div className="opt">
            <div>
              <b>Reset progress</b>
              <p className="small muted">Clears lessons, quizzes and XP. Your account stays.</p>
            </div>
            <Button
              size="sm"
              variant="quiet"
              onClick={() => { progress.reset(); toast('Demo progress cleared'); }}
            >
              Reset
            </Button>
          </div>

          <div className="opt danger">
            <div>
              <b>Delete account</b>
              <p className="small muted">Removes the profile and signs you out. This cannot be undone.</p>
            </div>
            <Button size="sm" variant="quiet" onClick={() => setConfirmDelete(true)}>
              <Icon name="trash" />Delete
            </Button>
          </div>
        </Card>
      </div>

      <Modal
        open={confirmDelete}
        onClose={() => setConfirmDelete(false)}
        kicker="delete account"
        title="Delete this account?"
        footer={
          <>
            <Button variant="quiet" onClick={() => setConfirmDelete(false)}>Keep my account</Button>
            <Button onClick={deleteAccount}>Delete account</Button>
          </>
        }
      >
        <p className="body">
          Your profile, progress and preferences are removed from this browser and you are signed out.
          In the preview nothing leaves this device, so there is nothing to recover afterwards.
        </p>
      </Modal>
    </>
  );
}
