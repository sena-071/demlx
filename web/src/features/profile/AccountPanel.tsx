import { useEffect, useRef, useState } from 'react';
import { Button } from '@/components/ui/Button';
import { Card } from '@/components/ui/Card';
import { FieldError } from '@/components/ui/Field';
import { Icon } from '@/components/ui/Icon';
import { useToast } from '@/app/ToastProvider';
import { useProgress } from '@/hooks/useProgress';
import { useSession } from '@/hooks/useSession';
import { courseProgress, progress, tierOf } from '@/services/progress';
import { fullDate, initials } from '@/lib/format';
import type { ContentLibrary } from '@/types';

const MAX_PHOTO_BYTES = 5 * 1024 * 1024;
const AVATAR_SIDE = 256;

/** Centre-crop and shrink an image in the browser before storing it. */
function resizeToSquare(file: File): Promise<string> {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onerror = () => reject(new Error('unreadable'));
    reader.onload = () => {
      const img = new Image();
      img.onerror = () => reject(new Error('unreadable'));
      img.onload = () => {
        const canvas = document.createElement('canvas');
        canvas.width = AVATAR_SIDE;
        canvas.height = AVATAR_SIDE;
        const ctx = canvas.getContext('2d');
        if (!ctx) { reject(new Error('no canvas')); return; }
        const scale = Math.max(AVATAR_SIDE / img.width, AVATAR_SIDE / img.height);
        const w = img.width * scale;
        const h = img.height * scale;
        ctx.drawImage(img, (AVATAR_SIDE - w) / 2, (AVATAR_SIDE - h) / 2, w, h);
        resolve(canvas.toDataURL('image/jpeg', 0.86));
      };
      img.src = reader.result as string;
    };
    reader.readAsDataURL(file);
  });
}

/** Who you are on DEMLX, and the details you sign in with. */
export function AccountPanel({ library }: { library: ContentLibrary }) {
  const profile = useProgress();
  const session = useSession();
  const toast = useToast();
  const fileRef = useRef<HTMLInputElement>(null);

  const [name, setName] = useState(profile.name);
  const [bio, setBio] = useState(profile.bio);
  const [nameError, setNameError] = useState(false);
  const [saving, setSaving] = useState(false);

  useEffect(() => { setName(profile.name); setBio(profile.bio); }, [profile.name, profile.bio]);

  const tier = tierOf(profile);
  const started = Object.values(library.courses)
    .filter(c => courseProgress(profile, c.id, library.curricula[c.id]).started).length;
  const verified = Boolean(session?.verified);

  const pickPhoto = async (file: File | undefined) => {
    if (!file) return;
    if (!/^image\/(png|jpeg|webp)$/.test(file.type)) { toast('Use a PNG, JPG or WebP image', 'info'); return; }
    if (file.size > MAX_PHOTO_BYTES) { toast('That image is larger than 5 MB', 'info'); return; }
    try {
      const avatar = await resizeToSquare(file);
      progress.saveProfile({ avatar });
      toast('Photo updated');
    } catch {
      toast('That image could not be read', 'info');
    }
  };

  const save = (e: React.FormEvent) => {
    e.preventDefault();
    if (name.trim().length < 2) { setNameError(true); return; }
    setNameError(false);
    setSaving(true);
    window.setTimeout(() => {
      setSaving(false);
      progress.saveProfile({ name: name.trim(), bio: bio.trim() });
      toast('Account updated');
    }, 380);
  };

  return (
    <div className="acct-grid">
      <Card>
        <h3>Profile</h3>
        <p className="small muted mt-s">Shown on the leaderboard and on every certificate you earn.</p>

        <form className="mt-l" noValidate onSubmit={save}>
          <div className="photo-row">
            <span className="avatar avatar-xl" aria-hidden="true">
              {profile.avatar ? <img src={profile.avatar} alt="" /> : initials(profile.name)}
            </span>
            <div className="photo-copy">
              <b>Profile photo</b>
              <p className="small muted">PNG, JPG or WebP. A square image works best.</p>
              <div className="row mt-s" style={{ gap: 8, flexWrap: 'wrap' }}>
                <Button size="sm" variant="quiet" onClick={() => fileRef.current?.click()}>
                  <Icon name="upload" />Upload photo
                </Button>
                {profile.avatar ? (
                  <Button
                    size="sm"
                    variant="quiet"
                    onClick={() => { progress.saveProfile({ avatar: '' }); toast('Photo removed'); }}
                  >
                    <Icon name="trash" />Remove
                  </Button>
                ) : null}
              </div>
              <input
                className="sr"
                type="file"
                ref={fileRef}
                accept="image/png,image/jpeg,image/webp"
                aria-label="Upload a profile photo"
                onChange={e => { void pickPhoto(e.target.files?.[0]); e.target.value = ''; }}
              />
            </div>
          </div>

          <label className="field mt-l">
            <span className="label">Username</span>
            <input
              className="input"
              type="text"
              autoComplete="username"
              required
              minLength={2}
              maxLength={40}
              value={name}
              aria-invalid={nameError ? true : undefined}
              onChange={e => { setName(e.target.value); if (nameError) setNameError(false); }}
            />
            <FieldError show={nameError}>Use at least two characters.</FieldError>
          </label>

          <label className="field">
            <span className="label">Bio</span>
            <textarea
              className="textarea bio"
              rows={3}
              maxLength={180}
              placeholder="Describe yourself."
              value={bio}
              onChange={e => setBio(e.target.value)}
            />
            <span className="hint">{bio.length}/180</span>
          </label>

          <div className="row mt-l" style={{ gap: 10, flexWrap: 'wrap' }}>
            <Button type="submit" loading={saving}>Save changes</Button>
          </div>
        </form>
      </Card>

      <div className="acct-side">
        <Card>
          <h3>Sign in &amp; security</h3>
          <p className="small muted mt-s">The address you sign in with, and how to change your password.</p>

          <div className="acct-row mt-l">
            <div style={{ minWidth: 0 }}>
              <span className="spec">email</span>
              <b className="acct-value">{session?.email || 'not set in this preview'}</b>
            </div>
            <Button
              size="sm"
              variant="quiet"
              onClick={() => toast('Changing the email address arrives with the backend phase', 'info')}
            >
              Change
            </Button>
          </div>

          <div className="acct-row">
            <div style={{ minWidth: 0 }}>
              <span className="spec">verification</span>
              <b className="acct-value">
                <span className={`badge ${verified ? 'badge-done' : 'badge-red'}`}>
                  {verified ? 'Verified' : 'Not verified'}
                </span>
              </b>
              <p className="small muted mt-s">
                {verified
                  ? 'This address has been confirmed.'
                  : 'Confirm your address to secure the account and receive certificates.'}
              </p>
            </div>
            {verified ? null : (
              <Button
                size="sm"
                variant="quiet"
                onClick={() => toast('Verification emails are sent once the backend is connected', 'info')}
              >
                Resend email
              </Button>
            )}
          </div>

          <div className="acct-row">
            <div style={{ minWidth: 0 }}>
              <span className="spec">password</span>
              <b className="acct-value">••••••••</b>
            </div>
            <Button
              size="sm"
              variant="quiet"
              onClick={() => toast('Password reset arrives with the backend phase', 'info')}
            >
              Reset password
            </Button>
          </div>
        </Card>

        <Card>
          <h3>Overview</h3>
          <dl className="detail-list mt-l">
            <div><dt>Member since</dt><dd>{fullDate(profile.joined)}</dd></div>
            <div><dt>Level</dt><dd>{tier.current.name}</dd></div>
            <div><dt>Experience</dt><dd>{profile.xp} XP</dd></div>
            <div><dt>Courses started</dt><dd>{started} of {Object.keys(library.courses).length}</dd></div>
          </dl>
        </Card>
      </div>
    </div>
  );
}
