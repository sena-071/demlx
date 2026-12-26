/* ============================================================
   DEMLX — the account pages' newer words, in three languages:
   email and password (sign in, sign up, forgot and reset), the human
   check, the static preview's notes and account recovery by code.
   The password screens post only once Codex publishes the password
   endpoints (services/auth.ts, VITE_PASSWORD_AUTH); nothing here claims
   an email was sent unless the server said so.
   Placeholders: {n}, {email}, {sender}, {support}, {time}.
   The French and Arabic were written for these pages; a native speaker
   should read them before launch.
   ============================================================ */
import { useLocale } from '@/hooks/useLocale';
import { frenchSpaces } from '@/data/siteCopy';
import type { Locale } from '@/services/locale';

export interface AuthExtraCopy {
  password: {
    label: string; confirm: string; show: string; hide: string; forgot: string;
    rulesLabel: string; ruleLength: string; ruleEmail: string;
    empty: string; weak: string; mismatch: string; confirmEmpty: string;
  };
  signIn: { submit: string; noAccount: string; signUp: string };
  signUp: { title: string; head: string; lead: string; submit: string; emailHint: string; have: string; signIn: string };
  check: {
    label: string; loading: string; failed: string; retrying: string; retry: string; setup: string;
    unsupported: string; off: string; turnOn: string; missing: string; expired: string;
  };
  preview: { signIn: string; signUp: string; forgot: string; reset: string; go: string };
  forgot: {
    title: string; head: string; lead: string; submit: string; back: string;
    sentTitle: string; sentHead: string; sentLead: string; sentNote: string;
    resendIn: string; resend: string; change: string;
  };
  reset: {
    title: string; head: string; lead: string; newLabel: string; submit: string;
    missingHead: string; missingLead: string; expiredHead: string; expiredLead: string; newLink: string;
    doneHead: string; doneLead: string; signIn: string;
  };
  recover: { head: string; lead: string; submit: string; google: string; googleLink: string; doneLead: string };
  helpPw: { lead: string; items: { q: string; a: string }[]; forgotCta: string };
}

const en: AuthExtraCopy = {
  password: {
    label: 'Password',
    confirm: 'Confirm password',
    show: 'Show password',
    hide: 'Hide password',
    forgot: 'Forgot password?',
    rulesLabel: 'Your password needs',
    ruleLength: 'At least {n} characters',
    ruleEmail: 'To differ from your email address',
    empty: 'Enter your password.',
    weak: 'Use at least {n} characters, different from your email address.',
    mismatch: 'The passwords don’t match.',
    confirmEmpty: 'Enter the password again.',
  },
  signIn: { submit: 'Sign in', noAccount: 'Don’t have an account?', signUp: 'Sign up' },
  signUp: {
    title: 'Sign up',
    head: 'Start your journey.',
    lead: 'Create your DEMLX account. It’s free for now.',
    submit: 'Sign up',
    emailHint: 'We’ll send a code to confirm it’s yours.',
    have: 'Already have an account?',
    signIn: 'Sign in',
  },
  check: {
    label: 'Human check',
    loading: 'Loading the check…',
    failed: 'The check couldn’t load. Check your connection, then try again.',
    retrying: 'The check didn’t complete. It tries again by itself.',
    retry: 'Try again',
    setup: 'The check isn’t set up for this address yet, so this form can’t be sent from here.',
    unsupported: 'This browser can’t run the check. Try another browser.',
    off: 'The human check is turned off in Cookie Settings, so this form can’t be sent.',
    turnOn: 'Turn it on',
    missing: 'Complete the human check first.',
    expired: 'The check expired. It refreshes by itself.',
  },
  preview: {
    signIn: 'This preview isn’t connected to the DEMLX server, so no one is signed in and nothing you typed was sent.',
    signUp: 'This preview isn’t connected to the DEMLX server, so no account was created and nothing you typed was sent.',
    forgot: 'This preview isn’t connected to the DEMLX server, so no email was sent. On the live site, a link to reset the password goes to that address if it has a DEMLX account.',
    reset: 'This preview can’t change passwords. Nothing you typed was sent.',
    go: 'Explore the preview',
  },
  forgot: {
    title: 'Reset your password',
    head: 'Forgot your password?',
    lead: 'Enter the email address you signed up with and we’ll send you a link to choose a new one.',
    submit: 'Send reset link',
    back: 'Back to sign in',
    sentTitle: 'Check your email',
    sentHead: 'Check your email.',
    sentLead: 'If there’s a DEMLX account for {email}, a link to reset its password is on its way.',
    sentNote: 'The link works once and expires soon. It comes from {sender}; if it isn’t there in a few minutes, check your spam folder.',
    resendIn: 'You can ask for another link in {time}.',
    resend: 'Send another link',
    change: 'Use a different email',
  },
  reset: {
    title: 'Choose a new password',
    head: 'Choose a new password.',
    lead: 'Pick one you haven’t used on DEMLX before.',
    newLabel: 'New password',
    submit: 'Reset password',
    missingHead: 'This link is incomplete.',
    missingLead: 'Open the link in your email again, or ask for a new one.',
    expiredHead: 'This link no longer works.',
    expiredLead: 'Reset links work once and expire after a while. Ask for a new one.',
    newLink: 'Ask for a new link',
    doneHead: 'Your password is reset.',
    doneLead: 'You can now sign in with your new password.',
    signIn: 'Sign in',
  },
  recover: {
    head: 'Lost a device?',
    lead: 'Recover your account with a code sent to your email. Signing in with it signs you out everywhere else.',
    submit: 'Email me a recovery code',
    google: 'Signed up with Google? Use Google’s own recovery.',
    googleLink: 'Google account recovery',
    doneLead: 'Your account is recovered. Every other device was signed out.',
  },
  helpPw: {
    lead: 'Most sign-in problems have a quick fix.',
    items: [
      { q: 'You forgot your password', a: 'Ask for a reset link. It goes to the email address you signed up with.' },
      { q: 'The email hasn’t arrived', a: 'It can take a few minutes. Check your spam or promotions folder, and that the address is spelled right. Our emails come from {sender}.' },
      { q: 'You can’t open that inbox any more', a: 'Your account belongs to your email address. Write to {support} from an address you can use, tell us the old one, and we’ll look into it with you.' },
    ],
    forgotCta: 'Reset your password',
  },
};

const fr: AuthExtraCopy = {
  password: {
    label: 'Mot de passe',
    confirm: 'Confirmer le mot de passe',
    show: 'Afficher le mot de passe',
    hide: 'Masquer le mot de passe',
    forgot: 'Mot de passe oublié ?',
    rulesLabel: 'Votre mot de passe doit',
    ruleLength: 'Compter au moins {n} caractères',
    ruleEmail: 'Être différent de votre adresse e-mail',
    empty: 'Saisissez votre mot de passe.',
    weak: 'Utilisez au moins {n} caractères, différents de votre adresse e-mail.',
    mismatch: 'Les mots de passe ne correspondent pas.',
    confirmEmpty: 'Saisissez à nouveau le mot de passe.',
  },
  signIn: { submit: 'Se connecter', noAccount: 'Pas encore de compte ?', signUp: 'S’inscrire' },
  signUp: {
    title: 'Inscription',
    head: 'Commencez votre parcours.',
    lead: 'Créez votre compte DEMLX. C’est gratuit pour le moment.',
    submit: 'S’inscrire',
    emailHint: 'Nous vous enverrons un code pour confirmer qu’elle est à vous.',
    have: 'Vous avez déjà un compte ?',
    signIn: 'Se connecter',
  },
  check: {
    label: 'Vérification humaine',
    loading: 'Chargement de la vérification…',
    failed: 'La vérification n’a pas pu se charger. Vérifiez votre connexion, puis réessayez.',
    retrying: 'La vérification n’a pas abouti. Elle recommence d’elle-même.',
    retry: 'Réessayer',
    setup: 'La vérification n’est pas encore configurée pour cette adresse : ce formulaire ne peut pas être envoyé d’ici.',
    unsupported: 'Ce navigateur ne peut pas exécuter la vérification. Essayez un autre navigateur.',
    off: 'La vérification humaine est désactivée dans les paramètres des cookies : ce formulaire ne peut pas être envoyé.',
    turnOn: 'L’activer',
    missing: 'Terminez d’abord la vérification humaine.',
    expired: 'La vérification a expiré. Elle se renouvelle d’elle-même.',
  },
  preview: {
    signIn: 'Cet aperçu n’est pas relié au serveur DEMLX : personne n’est connecté et rien de ce que vous avez saisi n’a été envoyé.',
    signUp: 'Cet aperçu n’est pas relié au serveur DEMLX : aucun compte n’a été créé et rien de ce que vous avez saisi n’a été envoyé.',
    forgot: 'Cet aperçu n’est pas relié au serveur DEMLX, aucun e-mail n’a donc été envoyé. Sur le site, un lien pour réinitialiser le mot de passe part vers cette adresse si elle a un compte DEMLX.',
    reset: 'Cet aperçu ne peut pas changer de mot de passe. Rien de ce que vous avez saisi n’a été envoyé.',
    go: 'Explorer l’aperçu',
  },
  forgot: {
    title: 'Réinitialiser le mot de passe',
    head: 'Mot de passe oublié ?',
    lead: 'Saisissez l’adresse e-mail de votre compte : nous vous enverrons un lien pour en choisir un nouveau.',
    submit: 'Envoyer le lien',
    back: 'Retour à la connexion',
    sentTitle: 'Consultez vos e-mails',
    sentHead: 'Consultez vos e-mails.',
    sentLead: 'S’il existe un compte DEMLX pour {email}, un lien pour réinitialiser son mot de passe est en route.',
    sentNote: 'Le lien ne sert qu’une fois et expire rapidement. Il vient de {sender} ; s’il n’est pas arrivé d’ici quelques minutes, regardez dans vos spams.',
    resendIn: 'Vous pourrez demander un autre lien dans {time}.',
    resend: 'Envoyer un autre lien',
    change: 'Utiliser une autre adresse',
  },
  reset: {
    title: 'Nouveau mot de passe',
    head: 'Choisissez un nouveau mot de passe.',
    lead: 'Choisissez-en un que vous n’avez pas encore utilisé sur DEMLX.',
    newLabel: 'Nouveau mot de passe',
    submit: 'Réinitialiser le mot de passe',
    missingHead: 'Ce lien est incomplet.',
    missingLead: 'Ouvrez à nouveau le lien reçu par e-mail, ou demandez-en un nouveau.',
    expiredHead: 'Ce lien ne fonctionne plus.',
    expiredLead: 'Les liens de réinitialisation ne servent qu’une fois et expirent au bout d’un moment. Demandez-en un nouveau.',
    newLink: 'Demander un nouveau lien',
    doneHead: 'Votre mot de passe est réinitialisé.',
    doneLead: 'Vous pouvez maintenant vous connecter avec votre nouveau mot de passe.',
    signIn: 'Se connecter',
  },
  recover: {
    head: 'Un appareil perdu ?',
    lead: 'Récupérez votre compte avec un code envoyé par e-mail. Vous connecter avec ce code vous déconnecte partout ailleurs.',
    submit: 'Recevoir un code de récupération',
    google: 'Inscrit avec Google ? Utilisez la récupération de compte de Google.',
    googleLink: 'Récupération de compte Google',
    doneLead: 'Votre compte est récupéré. Tous les autres appareils ont été déconnectés.',
  },
  helpPw: {
    lead: 'La plupart des problèmes de connexion se règlent vite.',
    items: [
      { q: 'Vous avez oublié votre mot de passe', a: 'Demandez un lien de réinitialisation. Il est envoyé à l’adresse e-mail de votre compte.' },
      { q: 'L’e-mail n’est pas arrivé', a: 'Cela peut prendre quelques minutes. Regardez dans vos spams ou l’onglet Promotions, et vérifiez l’orthographe de l’adresse. Nos e-mails viennent de {sender}.' },
      { q: 'Vous n’avez plus accès à cette boîte', a: 'Votre compte est lié à votre adresse e-mail. Écrivez à {support} depuis une adresse que vous utilisez, indiquez l’ancienne, et nous regarderons cela avec vous.' },
    ],
    forgotCta: 'Réinitialiser le mot de passe',
  },
};

const ar: AuthExtraCopy = {
  password: {
    label: 'كلمة المرور',
    confirm: 'تأكيد كلمة المرور',
    show: 'إظهار كلمة المرور',
    hide: 'إخفاء كلمة المرور',
    forgot: 'نسيت كلمة المرور؟',
    rulesLabel: 'يجب أن تكون كلمة المرور',
    ruleLength: 'من {n} أحرف على الأقل',
    ruleEmail: 'مختلفة عن بريدك الإلكتروني',
    empty: 'أدخل كلمة المرور.',
    weak: 'استخدم {n} أحرف على الأقل، على ألا تكون بريدك الإلكتروني.',
    mismatch: 'كلمتا المرور غير متطابقتين.',
    confirmEmpty: 'أدخل كلمة المرور مرة أخرى.',
  },
  signIn: { submit: 'تسجيل الدخول', noAccount: 'ليس لديك حساب؟', signUp: 'أنشئ حسابًا' },
  signUp: {
    title: 'إنشاء حساب',
    head: 'ابدأ رحلتك.',
    lead: 'أنشئ حسابك في DEMLX. التسجيل مجاني حاليًا.',
    submit: 'إنشاء الحساب',
    emailHint: 'سنرسل إليك رمزًا لنتأكد أن البريد لك.',
    have: 'لديك حساب بالفعل؟',
    signIn: 'سجّل الدخول',
  },
  check: {
    label: 'التحقق البشري',
    loading: 'جارٍ تحميل التحقق…',
    failed: 'تعذّر تحميل التحقق. تحقّق من اتصالك ثم حاول مجددًا.',
    retrying: 'لم يكتمل التحقق، وسيُعاد تلقائيًا.',
    retry: 'حاول مجددًا',
    setup: 'التحقق غير مُعَدّ لهذا العنوان بعد، لذا لا يمكن إرسال هذا النموذج من هنا.',
    unsupported: 'لا يستطيع هذا المتصفح تشغيل التحقق. جرّب متصفحًا آخر.',
    off: 'التحقق البشري مُعطَّل في إعدادات ملفات تعريف الارتباط، لذا لا يمكن إرسال هذا النموذج.',
    turnOn: 'فعِّله',
    missing: 'أكمل التحقق البشري أولًا.',
    expired: 'انتهت صلاحية التحقق، وسيتجدد تلقائيًا.',
  },
  preview: {
    signIn: 'هذه المعاينة غير متصلة بخادم DEMLX، فلم يُسجَّل دخول أحد ولم يُرسَل شيء مما كتبته.',
    signUp: 'هذه المعاينة غير متصلة بخادم DEMLX، فلم يُنشأ أي حساب ولم يُرسَل شيء مما كتبته.',
    forgot: 'هذه المعاينة غير متصلة بخادم DEMLX، لذا لم يُرسَل أي بريد. على الموقع، يُرسَل رابط إعادة تعيين كلمة المرور إلى هذا العنوان إن كان له حساب في DEMLX.',
    reset: 'لا تستطيع هذه المعاينة تغيير كلمات المرور، ولم يُرسَل شيء مما كتبته.',
    go: 'استكشف المعاينة',
  },
  forgot: {
    title: 'إعادة تعيين كلمة المرور',
    head: 'نسيت كلمة المرور؟',
    lead: 'أدخل البريد الإلكتروني الذي سجّلت به، وسنرسل إليك رابطًا لاختيار كلمة مرور جديدة.',
    submit: 'أرسل رابط إعادة التعيين',
    back: 'العودة إلى تسجيل الدخول',
    sentTitle: 'تحقّق من بريدك',
    sentHead: 'تحقّق من بريدك.',
    sentLead: 'إن كان هناك حساب في DEMLX للبريد {email}، فرابط إعادة تعيين كلمة المرور في طريقه إليك.',
    sentNote: 'يعمل الرابط مرة واحدة وتنتهي صلاحيته قريبًا. يصلك من {sender}؛ وإن لم يصل خلال دقائق فتفقّد مجلد الرسائل غير المرغوب فيها.',
    resendIn: 'يمكنك طلب رابط آخر بعد {time}.',
    resend: 'أرسل رابطًا آخر',
    change: 'استخدم بريدًا آخر',
  },
  reset: {
    title: 'اختر كلمة مرور جديدة',
    head: 'اختر كلمة مرور جديدة.',
    lead: 'اختر كلمة مرور لم تستخدمها في DEMLX من قبل.',
    newLabel: 'كلمة المرور الجديدة',
    submit: 'إعادة تعيين كلمة المرور',
    missingHead: 'هذا الرابط غير مكتمل.',
    missingLead: 'افتح الرابط من بريدك مرة أخرى، أو اطلب رابطًا جديدًا.',
    expiredHead: 'هذا الرابط لم يعد يعمل.',
    expiredLead: 'روابط إعادة التعيين تعمل مرة واحدة وتنتهي صلاحيتها بعد مدة. اطلب رابطًا جديدًا.',
    newLink: 'اطلب رابطًا جديدًا',
    doneHead: 'أُعيد تعيين كلمة المرور.',
    doneLead: 'يمكنك الآن تسجيل الدخول بكلمة المرور الجديدة.',
    signIn: 'تسجيل الدخول',
  },
  recover: {
    head: 'فقدت جهازًا؟',
    lead: 'استعد حسابك برمز يصلك على بريدك. تسجيل الدخول به يُخرجك من كل الأجهزة الأخرى.',
    submit: 'أرسل لي رمز الاستعادة',
    google: 'سجّلت عبر Google؟ استخدم استعادة الحساب من Google.',
    googleLink: 'استعادة حساب Google',
    doneLead: 'استُعيد حسابك، وسُجِّل الخروج من كل الأجهزة الأخرى.',
  },
  helpPw: {
    lead: 'معظم مشكلات تسجيل الدخول لها حل سريع.',
    items: [
      { q: 'نسيت كلمة المرور', a: 'اطلب رابط إعادة التعيين، وسيصلك على البريد الذي سجّلت به.' },
      { q: 'لم يصل البريد', a: 'قد يستغرق دقائق. تفقّد مجلد الرسائل غير المرغوب فيها أو العروض، وتأكد من كتابة العنوان صحيحًا. تصلك رسائلنا من {sender}.' },
      { q: 'لم يعد بإمكانك فتح ذلك البريد', a: 'حسابك مرتبط ببريدك الإلكتروني. راسل {support} من عنوان تستخدمه، واذكر العنوان القديم، وسنبحث الأمر معك.' },
    ],
    forgotCta: 'إعادة تعيين كلمة المرور',
  },
};

const COPY: Record<Locale, AuthExtraCopy> = { en, fr: frenchSpaces(fr), ar };

export function useAuthExtra(): AuthExtraCopy {
  return COPY[useLocale()];
}
