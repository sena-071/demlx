import { Link } from 'react-router-dom';
import { Brand } from '@/components/ui/Brand';
import { EmptyState } from '@/components/ui/EmptyState';
import { LinkButton } from '@/components/ui/Button';
import { useCopy, useLocale } from '@/hooks/useLocale';
import { usePageTitle } from '@/hooks/usePageTitle';
import { useSession } from '@/hooks/useSession';
import { isRtl } from '@/services/locale';

/** Nothing at this address. */
export default function NotFound() {
  const t = useCopy().lost;
  const dir = isRtl(useLocale()) ? 'rtl' : 'ltr';
  usePageTitle(t.title);
  const session = useSession();

  return (
    <div className="auth">
      <Link className="btn-back" to="/" dir={dir}>{t.back}</Link>
      <div className="wrap" style={{ maxWidth: 560 }}>
        <div style={{ display: 'flex', justifyContent: 'center', marginBottom: 26 }}>
          <Brand to="/" />
        </div>
        <div dir={dir}>
          <EmptyState
            icon="info"
            title={t.title}
            action={
              <LinkButton to={session ? '/path' : '/'}>
                {session ? t.path : t.back}
              </LinkButton>
            }
          >
            {t.body}
          </EmptyState>
        </div>
      </div>
    </div>
  );
}
