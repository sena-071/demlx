/* ============================================================
   DEMLX — the certificate check, in three languages
   The public page a certificate's QR code opens (pages/Verify.tsx). It
   only repeats what the API says about a certificate; nothing here
   decides whether one is genuine.

   The French and Arabic were written for this page, not translated word
   for word; a native speaker should read them before launch.
   ============================================================ */
import { useLocale } from '@/hooks/useLocale';
import { frenchSpaces } from '@/data/siteCopy';
import type { Locale } from '@/services/locale';

export interface VerifyCopy {
  title: string;
  /** heard, not seen: the heading over the answer */
  result: string;
  lead: string;
  checking: string;
  found: string;
  kind: string;
  name: string;
  subject: string;
  issued: string;
  id: string;
  meaning: string;
  missing: string;
  unavailable: string;
  home: string;
}

const en: VerifyCopy = {
  title: 'Verify a certificate',
  result: 'Result',
  lead: 'Check a DEMLX certificate of participation by its ID.',
  checking: 'Checking this certificate…',
  found: 'DEMLX issued this certificate.',
  kind: 'Certificate of Participation',
  name: 'Issued to',
  subject: 'Earned on',
  issued: 'Issued',
  id: 'Certificate ID',
  meaning: 'It records participation and completed coursework. It is not an accredited academic qualification or a professional certification.',
  missing: 'No certificate has this ID. Check that it was entered in full. A certificate is also removed when its owner deletes their account.',
  unavailable: 'Certificates cannot be checked on this site yet. Please try again later.',
  home: 'Back to DEMLX',
};

const fr: VerifyCopy = {
  title: 'Vérifier un certificat',
  result: 'Résultat',
  lead: 'Vérifiez un certificat de participation DEMLX grâce à son identifiant.',
  checking: 'Vérification en cours…',
  found: 'Ce certificat a bien été délivré par DEMLX.',
  kind: 'Certificat de participation',
  name: 'Délivré à',
  subject: 'Obtenu pour',
  issued: 'Délivré le',
  id: 'Identifiant du certificat',
  meaning: 'Il atteste une participation et un travail accompli. Ce n’est ni un diplôme reconnu ni une certification professionnelle.',
  missing: 'Aucun certificat ne porte cet identifiant. Vérifiez qu’il a été saisi en entier. Un certificat est aussi supprimé quand son titulaire supprime son compte.',
  unavailable: 'Les certificats ne peuvent pas encore être vérifiés sur ce site. Merci de réessayer plus tard.',
  home: 'Retour à DEMLX',
};

const ar: VerifyCopy = {
  title: 'التحقق من شهادة',
  result: 'النتيجة',
  lead: 'تحقّق من شهادة مشاركة صادرة عن DEMLX عبر معرّفها.',
  checking: 'جارٍ التحقق من الشهادة…',
  found: 'أصدرت DEMLX هذه الشهادة.',
  kind: 'شهادة مشاركة',
  name: 'صادرة باسم',
  subject: 'نالها في',
  issued: 'تاريخ الإصدار',
  id: 'معرّف الشهادة',
  meaning: 'تثبت المشاركة وإنجاز العمل المطلوب. وليست مؤهلًا أكاديميًا معتمدًا ولا شهادة مهنية.',
  missing: 'لا توجد شهادة بهذا المعرّف. تأكّد من إدخاله كاملًا. تُحذف الشهادة أيضًا عندما يحذف صاحبها حسابه.',
  unavailable: 'لا يمكن التحقق من الشهادات على هذا الموقع بعد. يُرجى المحاولة لاحقًا.',
  home: 'العودة إلى DEMLX',
};

const COPY: Record<Locale, VerifyCopy> = { en, fr: frenchSpaces(fr), ar };

export function useVerifyCopy(): VerifyCopy {
  return COPY[useLocale()];
}
