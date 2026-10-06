/* ============================================================
   DEMLX — the questions people ask before they start
   Content only. The section that renders it lives in
   features/home/FaqSection.tsx.
   ============================================================ */

import type { FaqItem } from '@/types';

export const FAQ: FaqItem[] = [
  {
    q: 'Do I need experience to start?',
    a: 'No. The path opens at your first line of Python and assumes nothing before it: no degree, '
      + 'no prior code, no paid tools and no cohort to wait for. A browser and an hour at a time is '
      + 'the whole entry requirement.',
  },
  {
    q: 'What language is the content in?',
    a: 'We teach with written documentation, and today that documentation is in English, because '
      + 'English is the language of the tools, the error messages and the docs you will meet every '
      + 'day after this. Every lesson is readable in English right now. An Arabic translation is '
      + 'being prepared, and videos in our local language come after it.',
  },
  {
    q: 'How much does it cost?',
    a: 'Free to start. You create an account, the path opens, and you work through it at your own pace.',
  },
  {
    q: 'How long does it take?',
    a: 'As long as you need it to. Nothing is timed and nothing expires: progress is counted in lessons, '
      + 'exercises, quizzes and track assessments, so an hour a day moves you as surely as a whole weekend.',
  },
  {
    q: 'Do I need to install anything?',
    a: 'Not to begin. The lessons, the exercises and the quizzes all run here in the browser, so you can '
      + 'start on whatever machine you already have in front of you.',
  },
  {
    q: 'Which track should I start with?',
    a: 'Either one. Data Engineering and Machine Learning share the same foundations, so the first '
      + 'courses are identical whichever you pick. Follow the path and choose a side once the ground '
      + 'under both feels familiar.',
  },
  {
    q: 'Is there a community?',
    a: 'Yes, and it is free and open to every learner on the platform. The Discord and WhatsApp groups '
      + 'go live with the next release, and the community pages tell you the moment they open.',
  },
];
