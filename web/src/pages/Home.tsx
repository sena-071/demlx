import { LinkButton } from '@/components/ui/Button';
import { Icon } from '@/components/ui/Icon';
import { AboutSection } from '@/features/home/AboutSection';
import { ContactSection } from '@/features/home/ContactSection';
import { Curriculum } from '@/features/home/Curriculum';
import { FaqSection } from '@/features/home/FaqSection';
import { Outcomes } from '@/features/home/Outcomes';
import { Projects } from '@/features/home/Projects';
import { SampleLesson } from '@/features/home/SampleLesson';
import { StageWindow } from '@/features/home/StageWindow';
import { useLanding } from '@/hooks/useLanding';
import { usePageTitle } from '@/hooks/usePageTitle';

/** The public landing page: what you will be able to do, the whole
    curriculum, part of a real lesson to try, the projects, then who is
    behind it and how to reach them. */
export default function Home() {
  const t = useLanding();
  usePageTitle(t.title);

  return (
    <div className="lp">
      <section className="lp-hero">
        <div className="lp-wrap">
          <h1>
            {t.hero.a} <span>{t.hero.b}</span> {t.hero.and}<span>{t.hero.c}</span>
          </h1>
          <div className="lp-hero-body">
            <div className="lp-hero-copy">
              <p className="lp-lead">{t.hero.lead}</p>
              <div className="lp-actions">
                <LinkButton to="/register" size="lg">
                  {t.hero.start} <Icon name="arrow" className="arr" />
                </LinkButton>
                <a className="btn btn-ghost btn-lg" href="#curriculum">{t.hero.explore}</a>
              </div>
              <p className="lp-from">{t.hero.note}</p>
            </div>
            <StageWindow />
          </div>
        </div>
      </section>

      <Outcomes />
      <Curriculum />
      <SampleLesson />
      <Projects />
      <AboutSection />
      <FaqSection />
      <ContactSection />
    </div>
  );
}
