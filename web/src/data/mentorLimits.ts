/* ============================================================
   DEMLX — what Mentor says about its usage limits, in three languages
   Every learner has the same access to Mentor, under the same limits; the
   API sets and counts them (services/mentorLimits.ts). These lines only
   report what it said. They never promise unlimited use.

   The French and Arabic were written for this interface, not translated
   word for word; a native speaker should read them before launch.
   ============================================================ */
import { useLocale } from '@/hooks/useLocale';
import { frenchSpaces } from '@/data/siteCopy';
import type { Locale } from '@/services/locale';

/** {n} and {total} are numbers the API reports; {when} is a relative time. */
export interface MentorLimitsCopy {
  /** under the welcome, before the first question */
  note: string;
  left: string;
  /** the learner's own questions are used up for now */
  used: string;
  /** a limit was reached (the API does not say which) */
  busy: string;
  when: string;
  later: string;
  /** Mentor is switched off on the API */
  off: string;
  /** shown on the sample states the preview build can display */
  sample: string;
}

const en: MentorLimitsCopy = {
  note: 'Every DEMLX learner has the same access to Mentor, within usage limits that apply to everyone equally.',
  left: 'Questions left: {n} of {total}',
  used: 'You’ve used your Mentor questions for now. The limits are the same for every learner and keep Mentor available to everyone.',
  busy: 'Mentor has reached a usage limit for now. The limits are the same for every learner and keep Mentor available to everyone.',
  when: 'You can ask again {when}.',
  later: 'You can ask again a little later.',
  off: 'Mentor isn’t available right now. Please try again later.',
  sample: 'sample',
};

const fr: MentorLimitsCopy = {
  note: 'Chaque apprenant DEMLX a le même accès au Mentor, dans des limites d’utilisation identiques pour tous.',
  left: 'Questions restantes : {n} sur {total}',
  used: 'Vous avez utilisé vos questions au Mentor pour le moment. Les limites sont les mêmes pour tous les apprenants et permettent au Mentor de rester disponible pour chacun.',
  busy: 'Le Mentor a atteint une limite d’utilisation pour le moment. Les limites sont les mêmes pour tous les apprenants et permettent au Mentor de rester disponible pour chacun.',
  when: 'Vous pourrez reposer une question {when}.',
  later: 'Vous pourrez reposer une question un peu plus tard.',
  off: 'Le Mentor n’est pas disponible pour le moment. Merci de réessayer plus tard.',
  sample: 'exemple',
};

const ar: MentorLimitsCopy = {
  note: 'يحظى كل متعلّم في DEMLX بالوصول نفسه إلى المرشد، ضمن حدود استخدام واحدة للجميع.',
  left: 'الأسئلة المتبقية: {n} من {total}',
  used: 'لقد استخدمت أسئلتك للمرشد في الوقت الحالي. الحدود واحدة لجميع المتعلّمين، وتُبقي المرشد متاحًا للجميع.',
  busy: 'بلغ المرشد حدًّا للاستخدام في الوقت الحالي. الحدود واحدة لجميع المتعلّمين، وتُبقي المرشد متاحًا للجميع.',
  when: 'يمكنك أن تسأل مجددًا {when}.',
  later: 'يمكنك أن تسأل مجددًا بعد قليل.',
  off: 'المرشد غير متاح حاليًا. يُرجى المحاولة لاحقًا.',
  sample: 'مثال',
};

const COPY: Record<Locale, MentorLimitsCopy> = { en, fr: frenchSpaces(fr), ar };

export function useMentorLimitsCopy(): MentorLimitsCopy {
  return COPY[useLocale()];
}

/** Fills {name} slots; numbers and times come formatted from the caller. */
export function fill(text: string, values: Record<string, string | number>): string {
  return text.replace(/\{(\w+)\}/g, (all, key: string) => (key in values ? String(values[key]) : all));
}
