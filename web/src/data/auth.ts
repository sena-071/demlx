/* ============================================================
   DEMLX — sign in, register, verification and sign-in help,
   in three languages
   The backend signs in by emailed code today (services/auth.ts); the
   email and password words live in data/authExtra.ts, used once the
   password switch is on, or in the static preview, which sends nothing.
   Every message here describes something the server really does; none
   of it promises a feature the backend does not have.

   The French and Arabic were written for these pages, not translated word
   for word; a native speaker should read them before launch.
   Placeholders: {email}, {time} (m:ss), {n}, {when} ("in 14 minutes",
   from Intl.RelativeTimeFormat), {id}.
   ============================================================ */
import { useLocale } from '@/hooks/useLocale';
import { frenchSpaces } from '@/data/siteCopy';
import type { Locale } from '@/services/locale';
import type { AuthProblem } from '@/services/auth';

export interface AuthCopy {
  back: string;
  or: string;
  email: string;
  badEmail: string;
  google: {
    cta: string; busy: string; off: string;
    cancelled: string; conflict: string; unavailable: string; failed: string;
  };
  signIn: {
    title: string; head: string; lead: string; hint: string; submit: string;
    newHere: string; create: string; help: string; expired: string; reauth: string; signedOut: string;
  };
  register: {
    title: string; head: string; lead: string;
    name: string; nameHint: string; badName: string; hint: string;
    /** before, the terms link, between, the privacy link, after */
    terms: [string, string, string, string, string];
    badTerms: string; googleTerms: string; submit: string; have: string; signIn: string; newTab: string;
  };
  verify: {
    title: string; head: string; lead: string; leadPreview: string; label: string; submit: string;
    expiresIn: string; expired: string; incomplete: string; wrong: string; wrongOne: string; locked: string;
    noAccount: string; create: string; disabled: string; contact: string;
    resendAsk: string; resend: string; resendIn: string; resent: string; change: string;
    done: string; doneLead: string; missingHead: string; missingLead: string; restart: string;
    preview: string; previewGo: string; previewCheck: string;
  };
  help: {
    title: string; head: string; lead: string;
    items: { q: string; a: string }[];
    contact: string; back: string;
  };
  problems: {
    offline: string; rate: string; email: string; unavailable: string; server: string;
    invalid: string; turnstile: string; credentials: string; unverified: string; googleOnly: string;
    link: string; preview: string; ref: string; signOut: string; retry: string; unknownHead: string; unknownLead: string;
  };
}

const en: AuthCopy = {
  back: 'Back to home',
  or: 'or',
  email: 'Email address',
  badEmail: 'Enter a valid email address, like name@example.com.',
  google: {
    cta: 'Continue with Google',
    busy: 'Opening Google…',
    off: 'Google sign-in isn’t available yet. Use your email address.',
    cancelled: 'Google sign-in was cancelled. Try again, or use your email address.',
    conflict: 'This email address already has a DEMLX account. Sign in with your email address instead.',
    unavailable: 'Google sign-in isn’t available right now. Use your email address.',
    failed: 'Google sign-in didn’t work. Try again, or use your email address.',
  },
  signIn: {
    title: 'Sign in',
    head: 'Welcome back.',
    lead: 'Pick up where you left off.',
    hint: 'We’ll email you an 8-digit code. No password needed.',
    submit: 'Send sign-in code',
    newHere: 'New to DEMLX?',
    create: 'Create an account',
    help: 'Trouble signing in?',
    expired: 'Your session has ended. Sign in again to continue.',
    reauth: 'To delete your account, sign in again first. You’ll then have five minutes to confirm.',
    signedOut: 'You’re signed out.',
  },
  register: {
    title: 'Create account',
    head: 'Your journey starts here.',
    lead: 'Create your account and start learning with DEMLX.',
    name: 'Full name',
    nameHint: 'As it should appear on your certificates.',
    badName: 'Enter your name, 2 to 80 characters, without < or >.',
    hint: 'We’ll email you an 8-digit code to confirm it’s yours.',
    terms: ['I agree to the ', 'Terms of Use', ' and the ', 'Privacy Policy', '.'],
    badTerms: 'Accept the Terms of Use and Privacy Policy to continue.',
    googleTerms: 'Accept the Terms of Use and Privacy Policy before continuing with Google.',
    submit: 'Create account',
    have: 'Already have an account?',
    signIn: 'Sign in',
    newTab: '(opens in a new tab)',
  },
  verify: {
    title: 'Check your email',
    head: 'Check your email.',
    lead: 'Enter the 8-digit code we sent to {email}.',
    leadPreview: 'On the live site, an 8-digit code goes to {email}.',
    label: 'Verification code',
    submit: 'Verify and continue',
    expiresIn: 'The code expires in {time}.',
    expired: 'This code has expired. Send a new one.',
    incomplete: 'Enter all 8 digits.',
    wrong: 'That code isn’t right. {n} tries left.',
    wrongOne: 'That code isn’t right. 1 try left.',
    locked: 'Too many wrong tries, so this code no longer works. Send a new one.',
    noAccount: 'There’s no DEMLX account for this email address, or it has been disabled.',
    create: 'Create an account',
    disabled: 'This account can’t sign in. Contact us if you think this is a mistake.',
    contact: 'Contact us',
    resendAsk: 'Didn’t get it? Check your spam folder, or',
    resend: 'send a new code',
    resendIn: 'You can send a new code in {time}.',
    resent: 'A new code is on its way. Use the newest one.',
    change: 'Use a different email',
    done: 'You’re in.',
    doneLead: 'Your email is verified. Opening your learning path…',
    missingHead: 'No code to check.',
    missingLead: 'Start from sign in and we’ll email you a fresh code.',
    restart: 'Go to sign in',
    preview: 'This preview isn’t connected to the DEMLX server, so no email was sent and codes can’t be checked.',
    previewGo: 'Explore the preview',
    previewCheck: 'Codes can’t be checked in this preview.',
  },
  help: {
    title: 'Trouble signing in',
    head: 'Trouble signing in?',
    lead: 'DEMLX doesn’t use passwords. Each time you sign in, we email you a one-time code, so there’s no password to forget or reset.',
    items: [
      { q: 'The code hasn’t arrived', a: 'It can take a minute. Check your spam or promotions folder, and make sure the address is spelled right. You can ask for a new code after a short wait.' },
      { q: 'The code doesn’t work', a: 'A code lasts 10 minutes, and only the newest one works. After five wrong tries a code stops working, so send a new one.' },
      { q: 'You can’t open that inbox any more', a: 'Your account belongs to your email address. Write to us from an address you can use, tell us the old one, and we’ll look into it with you.' },
    ],
    contact: 'Contact us',
    back: 'Back to sign in',
  },
  problems: {
    offline: 'You’re offline. Check your connection and try again.',
    rate: 'Too many attempts. Try again {when}.',
    email: 'We can’t send email right now. Try again in a few minutes.',
    unavailable: 'DEMLX can’t be reached right now. Try again in a few minutes.',
    server: 'Something went wrong on our side. Try again.',
    invalid: 'Something in the form wasn’t accepted. Check it and try again.',
    turnstile: 'The human check didn’t go through. Wait for it to refresh, then try again.',
    credentials: 'That email and password don’t match. Check them and try again.',
    unverified: 'Confirm your email address first: we sent you a code when you signed up.',
    googleOnly: 'This account signs in with Google. Use Continue with Google.',
    link: 'This link no longer works. Ask for a new one.',
    preview: 'This preview isn’t connected to the DEMLX server, so nothing was sent.',
    ref: 'Reference: {id}',
    signOut: 'You’re still signed in: DEMLX couldn’t be reached to sign you out. Try again.',
    retry: 'Try again',
    unknownHead: 'DEMLX can’t be reached.',
    unknownLead: 'We couldn’t check whether you’re signed in. Check your connection and try again.',
  },
};

const fr: AuthCopy = {
  back: 'Retour à l’accueil',
  or: 'ou',
  email: 'Adresse e-mail',
  badEmail: 'Saisissez une adresse e-mail valide, par exemple nom@exemple.com.',
  google: {
    cta: 'Continuer avec Google',
    busy: 'Ouverture de Google…',
    off: 'La connexion avec Google n’est pas encore disponible. Utilisez votre adresse e-mail.',
    cancelled: 'La connexion avec Google a été annulée. Réessayez, ou utilisez votre adresse e-mail.',
    conflict: 'Cette adresse e-mail a déjà un compte DEMLX. Connectez-vous plutôt avec votre adresse e-mail.',
    unavailable: 'La connexion avec Google n’est pas disponible pour le moment. Utilisez votre adresse e-mail.',
    failed: 'La connexion avec Google n’a pas abouti. Réessayez, ou utilisez votre adresse e-mail.',
  },
  signIn: {
    title: 'Connexion',
    head: 'Bon retour.',
    lead: 'Reprenez là où vous vous étiez arrêté.',
    hint: 'Nous vous envoyons un code à 8 chiffres. Aucun mot de passe.',
    submit: 'Recevoir le code',
    newHere: 'Nouveau sur DEMLX ?',
    create: 'Créer un compte',
    help: 'Un problème pour vous connecter ?',
    expired: 'Votre session a pris fin. Reconnectez-vous pour continuer.',
    reauth: 'Pour supprimer votre compte, reconnectez-vous d’abord. Vous aurez ensuite cinq minutes pour confirmer.',
    signedOut: 'Vous êtes déconnecté.',
  },
  register: {
    title: 'Créer un compte',
    head: 'Votre parcours commence ici.',
    lead: 'Créez votre compte et commencez à apprendre avec DEMLX.',
    name: 'Nom complet',
    nameHint: 'Tel qu’il doit figurer sur vos certificats.',
    badName: 'Saisissez votre nom, de 2 à 80 caractères, sans < ni >.',
    hint: 'Nous vous envoyons un code à 8 chiffres pour confirmer qu’elle est à vous.',
    terms: ['J’accepte les ', 'Conditions d’utilisation', ' et la ', 'Politique de confidentialité', '.'],
    badTerms: 'Acceptez les Conditions d’utilisation et la Politique de confidentialité pour continuer.',
    googleTerms: 'Acceptez les Conditions d’utilisation et la Politique de confidentialité avant de continuer avec Google.',
    submit: 'Créer mon compte',
    have: 'Vous avez déjà un compte ?',
    signIn: 'Se connecter',
    newTab: '(s’ouvre dans un nouvel onglet)',
  },
  verify: {
    title: 'Vérifiez vos e-mails',
    head: 'Vérifiez vos e-mails.',
    lead: 'Saisissez le code à 8 chiffres envoyé à {email}.',
    leadPreview: 'Sur le site en ligne, un code à 8 chiffres est envoyé à {email}.',
    label: 'Code de vérification',
    submit: 'Vérifier et continuer',
    expiresIn: 'Le code expire dans {time}.',
    expired: 'Ce code a expiré. Demandez-en un nouveau.',
    incomplete: 'Saisissez les 8 chiffres.',
    wrong: 'Ce code n’est pas le bon. Encore {n} essais.',
    wrongOne: 'Ce code n’est pas le bon. Encore 1 essai.',
    locked: 'Trop d’essais incorrects : ce code ne fonctionne plus. Demandez-en un nouveau.',
    noAccount: 'Aucun compte DEMLX n’existe pour cette adresse, ou il a été désactivé.',
    create: 'Créer un compte',
    disabled: 'Ce compte ne peut pas se connecter. Contactez-nous si vous pensez qu’il s’agit d’une erreur.',
    contact: 'Nous contacter',
    resendAsk: 'Rien reçu ? Regardez dans vos spams, ou',
    resend: 'demandez un nouveau code',
    resendIn: 'Vous pourrez demander un nouveau code dans {time}.',
    resent: 'Un nouveau code est en route. Utilisez le plus récent.',
    change: 'Utiliser une autre adresse',
    done: 'C’est fait.',
    doneLead: 'Votre adresse est vérifiée. Ouverture de votre parcours…',
    missingHead: 'Aucun code à vérifier.',
    missingLead: 'Repartez de la connexion et nous vous enverrons un nouveau code.',
    restart: 'Aller à la connexion',
    preview: 'Cet aperçu n’est pas relié au serveur DEMLX : aucun e-mail n’a été envoyé et les codes ne peuvent pas être vérifiés.',
    previewGo: 'Explorer l’aperçu',
    previewCheck: 'Les codes ne peuvent pas être vérifiés dans cet aperçu.',
  },
  help: {
    title: 'Problème de connexion',
    head: 'Un problème pour vous connecter ?',
    lead: 'DEMLX n’utilise pas de mot de passe. À chaque connexion, nous vous envoyons un code à usage unique : il n’y a donc aucun mot de passe à oublier ni à réinitialiser.',
    items: [
      { q: 'Le code n’arrive pas', a: 'Cela peut prendre une minute. Regardez dans vos spams ou l’onglet Promotions, et vérifiez l’orthographe de l’adresse. Vous pourrez demander un nouveau code après un court délai.' },
      { q: 'Le code ne fonctionne pas', a: 'Un code est valable 10 minutes, et seul le plus récent fonctionne. Après cinq essais incorrects, il ne fonctionne plus : demandez-en un nouveau.' },
      { q: 'Vous n’avez plus accès à cette boîte mail', a: 'Votre compte est lié à votre adresse e-mail. Écrivez-nous depuis une adresse que vous utilisez, indiquez l’ancienne, et nous examinerons la situation avec vous.' },
    ],
    contact: 'Nous contacter',
    back: 'Retour à la connexion',
  },
  problems: {
    offline: 'Vous êtes hors ligne. Vérifiez votre connexion et réessayez.',
    rate: 'Trop de tentatives. Réessayez {when}.',
    email: 'Nous ne pouvons pas envoyer d’e-mail pour le moment. Réessayez dans quelques minutes.',
    unavailable: 'DEMLX est injoignable pour le moment. Réessayez dans quelques minutes.',
    server: 'Une erreur s’est produite de notre côté. Réessayez.',
    invalid: 'Un élément du formulaire n’a pas été accepté. Vérifiez-le et réessayez.',
    turnstile: 'La vérification humaine n’est pas passée. Attendez qu’elle se renouvelle, puis réessayez.',
    credentials: 'Cette adresse e-mail et ce mot de passe ne correspondent pas. Vérifiez-les et réessayez.',
    unverified: 'Confirmez d’abord votre adresse e-mail : nous vous avons envoyé un code à l’inscription.',
    googleOnly: 'Ce compte se connecte avec Google. Utilisez « Continuer avec Google ».',
    link: 'Ce lien ne fonctionne plus. Demandez-en un nouveau.',
    preview: 'Cet aperçu n’est pas relié au serveur DEMLX : rien n’a été envoyé.',
    ref: 'Référence : {id}',
    signOut: 'Vous êtes toujours connecté : DEMLX est injoignable pour vous déconnecter. Réessayez.',
    retry: 'Réessayer',
    unknownHead: 'DEMLX est injoignable.',
    unknownLead: 'Impossible de vérifier si vous êtes connecté. Vérifiez votre connexion et réessayez.',
  },
};

const ar: AuthCopy = {
  back: 'العودة إلى الرئيسية',
  or: 'أو',
  email: 'البريد الإلكتروني',
  badEmail: 'أدخل بريدًا إلكترونيًّا صحيحًا، مثل name@example.com.',
  google: {
    cta: 'المتابعة عبر Google',
    busy: 'جارٍ فتح Google…',
    off: 'تسجيل الدخول عبر Google غير متاح بعد. استخدم بريدك الإلكتروني.',
    cancelled: 'أُلغي تسجيل الدخول عبر Google. أعد المحاولة أو استخدم بريدك الإلكتروني.',
    conflict: 'لهذا البريد الإلكتروني حساب في DEMLX بالفعل. سجّل الدخول ببريدك الإلكتروني بدلًا من ذلك.',
    unavailable: 'تسجيل الدخول عبر Google غير متاح حاليًا. استخدم بريدك الإلكتروني.',
    failed: 'لم ينجح تسجيل الدخول عبر Google. أعد المحاولة أو استخدم بريدك الإلكتروني.',
  },
  signIn: {
    title: 'تسجيل الدخول',
    head: 'أهلًا بعودتك.',
    lead: 'تابع من حيث توقفت.',
    hint: 'سنرسل إليك رمزًا من 8 أرقام. لا حاجة إلى كلمة مرور.',
    submit: 'أرسل رمز الدخول',
    newHere: 'جديد على DEMLX؟',
    create: 'أنشئ حسابًا',
    help: 'تواجه مشكلة في تسجيل الدخول؟',
    expired: 'انتهت جلستك. سجّل الدخول مجددًا للمتابعة.',
    reauth: 'لحذف حسابك، سجّل الدخول مجددًا أولًا، ثم أمامك خمس دقائق للتأكيد.',
    signedOut: 'سجّلت الخروج.',
  },
  register: {
    title: 'إنشاء حساب',
    head: 'رحلتك تبدأ من هنا.',
    lead: 'أنشئ حسابك وابدأ التعلّم مع DEMLX.',
    name: 'الاسم الكامل',
    nameHint: 'كما تريد أن يظهر على شهاداتك.',
    badName: 'أدخل اسمك، من حرفين إلى 80 حرفًا، دون < أو >.',
    hint: 'سنرسل إليك رمزًا من 8 أرقام لنتأكد أن البريد لك.',
    terms: ['أوافق على ', 'شروط الاستخدام', ' و', 'سياسة الخصوصية', '.'],
    badTerms: 'وافق على شروط الاستخدام وسياسة الخصوصية للمتابعة.',
    googleTerms: 'وافق على شروط الاستخدام وسياسة الخصوصية قبل المتابعة عبر Google.',
    submit: 'أنشئ الحساب',
    have: 'لديك حساب بالفعل؟',
    signIn: 'سجّل الدخول',
    newTab: '(يُفتح في علامة تبويب جديدة)',
  },
  verify: {
    title: 'تحقّق من بريدك',
    head: 'تحقّق من بريدك.',
    lead: 'أدخل الرمز المكوّن من 8 أرقام الذي أرسلناه إلى {email}.',
    leadPreview: 'في الموقع الفعلي، يصل رمز من 8 أرقام إلى {email}.',
    label: 'رمز التحقق',
    submit: 'تحقّق وتابع',
    expiresIn: 'تنتهي صلاحية الرمز بعد {time}.',
    expired: 'انتهت صلاحية هذا الرمز. اطلب رمزًا جديدًا.',
    incomplete: 'أدخل الأرقام الثمانية كلها.',
    wrong: 'هذا الرمز غير صحيح. المحاولات المتبقية: {n}.',
    wrongOne: 'هذا الرمز غير صحيح. بقيت محاولة واحدة.',
    locked: 'محاولات خاطئة كثيرة، لذا لم يعد هذا الرمز صالحًا. اطلب رمزًا جديدًا.',
    noAccount: 'لا يوجد حساب في DEMLX لهذا البريد الإلكتروني، أو أنه معطّل.',
    create: 'أنشئ حسابًا',
    disabled: 'لا يمكن لهذا الحساب تسجيل الدخول. تواصل معنا إن كنت ترى أن هذا خطأ.',
    contact: 'تواصل معنا',
    resendAsk: 'لم يصلك؟ تحقّق من مجلد الرسائل غير المرغوب فيها، أو',
    resend: 'اطلب رمزًا جديدًا',
    resendIn: 'يمكنك طلب رمز جديد بعد {time}.',
    resent: 'رمز جديد في الطريق إليك. استخدم الأحدث.',
    change: 'استخدم بريدًا آخر',
    done: 'تم.',
    doneLead: 'تم التحقق من بريدك. جارٍ فتح مسارك التعليمي…',
    missingHead: 'لا يوجد رمز للتحقق.',
    missingLead: 'ابدأ من صفحة تسجيل الدخول وسنرسل إليك رمزًا جديدًا.',
    restart: 'الذهاب إلى تسجيل الدخول',
    preview: 'هذه المعاينة غير متصلة بخادم DEMLX، لذا لم يُرسَل أي بريد ولا يمكن التحقق من الرموز.',
    previewGo: 'استكشف المعاينة',
    previewCheck: 'لا يمكن التحقق من الرموز في هذه المعاينة.',
  },
  help: {
    title: 'مشكلة في تسجيل الدخول',
    head: 'تواجه مشكلة في تسجيل الدخول؟',
    lead: 'لا يستخدم DEMLX كلمات مرور. في كل مرة تسجّل فيها الدخول نرسل إليك رمزًا لمرة واحدة، فلا توجد كلمة مرور لتنساها أو تعيد تعيينها.',
    items: [
      { q: 'لم يصل الرمز', a: 'قد يستغرق ذلك دقيقة. تحقّق من مجلد الرسائل غير المرغوب فيها أو العروض، وتأكد من كتابة العنوان بشكل صحيح. يمكنك طلب رمز جديد بعد قليل.' },
      { q: 'الرمز لا يعمل', a: 'الرمز صالح لمدة 10 دقائق، والأحدث وحده يعمل. بعد خمس محاولات خاطئة يتوقف الرمز عن العمل، فاطلب رمزًا جديدًا.' },
      { q: 'لم تعد تستطيع فتح ذلك البريد', a: 'حسابك مرتبط بعنوان بريدك الإلكتروني. راسلنا من عنوان تستخدمه، واذكر العنوان القديم، وسننظر في الأمر معك.' },
    ],
    contact: 'تواصل معنا',
    back: 'العودة إلى تسجيل الدخول',
  },
  problems: {
    offline: 'أنت غير متصل بالإنترنت. تحقّق من اتصالك وأعد المحاولة.',
    rate: 'محاولات كثيرة. أعد المحاولة {when}.',
    email: 'لا يمكننا إرسال البريد حاليًا. أعد المحاولة بعد دقائق.',
    unavailable: 'تعذّر الوصول إلى DEMLX حاليًا. أعد المحاولة بعد دقائق.',
    server: 'حدث خطأ من جهتنا. أعد المحاولة.',
    invalid: 'لم يُقبَل أحد حقول النموذج. راجعه وأعد المحاولة.',
    turnstile: 'لم يكتمل التحقق البشري. انتظر حتى يتجدد ثم حاول مجددًا.',
    credentials: 'البريد الإلكتروني وكلمة المرور غير متطابقين. تحقّق منهما وحاول مجددًا.',
    unverified: 'أكّد بريدك الإلكتروني أولًا: أرسلنا إليك رمزًا عند التسجيل.',
    googleOnly: 'هذا الحساب يسجّل الدخول عبر Google. استخدم «المتابعة عبر Google».',
    link: 'هذا الرابط لم يعد يعمل. اطلب رابطًا جديدًا.',
    preview: 'هذه المعاينة غير متصلة بخادم DEMLX، فلم يُرسَل شيء.',
    ref: 'المرجع: {id}',
    signOut: 'ما زلت مسجّل الدخول: تعذّر الوصول إلى DEMLX لتسجيل خروجك. أعد المحاولة.',
    retry: 'أعد المحاولة',
    unknownHead: 'تعذّر الوصول إلى DEMLX.',
    unknownLead: 'لم نتمكن من التحقق من تسجيل دخولك. تحقّق من اتصالك وأعد المحاولة.',
  },
};

const COPY: Record<Locale, AuthCopy> = { en, fr: frenchSpaces(fr), ar };

export function useAuthCopy(): AuthCopy {
  return COPY[useLocale()];
}

/** Fill {name} placeholders. */
export function fill(text: string, values: Record<string, string | number>): string {
  return text.replace(/\{(\w+)\}/g, (_, key: string) => (key in values ? String(values[key]) : `{${key}}`));
}

/** 9:41, for a countdown */
export function clock(ms: number): string {
  const s = Math.max(0, Math.ceil(ms / 1000));
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`;
}

/** "in 14 minutes" / "dans 14 minutes" / "خلال 14 دقيقة" */
export function within(seconds: number, lang: Locale): string {
  const rtf = new Intl.RelativeTimeFormat(lang, { numeric: 'auto' });
  if (seconds < 60) return rtf.format(Math.max(1, Math.ceil(seconds)), 'second');
  const minutes = Math.ceil(seconds / 60);
  return minutes < 90 ? rtf.format(minutes, 'minute') : rtf.format(Math.round(minutes / 60), 'hour');
}

/** What to tell the learner about a request that did not go through. */
export function describeProblem(p: AuthProblem, t: AuthCopy, lang: Locale): { text: string; detail?: string } {
  const detail = p.requestId ? fill(t.problems.ref, { id: p.requestId }) : undefined;
  switch (p.kind) {
    case 'offline': return { text: t.problems.offline };
    case 'rate': return { text: fill(t.problems.rate, { when: within(p.retryAfter ?? 60, lang) }) };
    case 'email': return { text: t.problems.email, detail };
    case 'invalid': return { text: t.problems.invalid, detail };
    case 'turnstile': return { text: t.problems.turnstile, detail };
    case 'credentials': return { text: t.problems.credentials };
    case 'unverified': return { text: t.problems.unverified };
    case 'google-only': return { text: t.problems.googleOnly };
    case 'link': return { text: t.problems.link };
    case 'preview': return { text: t.problems.preview };
    case 'unavailable': return { text: t.problems.unavailable, detail };
    default: return { text: t.problems.server, detail };
  }
}

/** The message a Google round trip came back with (?google=…). */
export function googleNotice(code: string | null, t: AuthCopy): { tone: 'error' | 'info'; text: string } | null {
  switch (code) {
    case 'cancelled': return { tone: 'info', text: t.google.cancelled };
    case 'conflict': return { tone: 'error', text: t.google.conflict };
    case 'unavailable': return { tone: 'error', text: t.google.unavailable };
    case 'failed': return { tone: 'error', text: t.google.failed };
    default: return null;
  }
}
