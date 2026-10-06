import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Icon } from '@/components/ui/Icon';
import { Reveal } from '@/components/ui/Reveal';
import { GuideBlocks } from '@/components/learning/GuideBlocks';
import { EnvironmentCheck } from '@/components/learning/EnvironmentCheck';
import { GUIDE, GUIDE_ORDER, TOOLS } from '@/data/guide';
import { usePageTitle } from '@/hooks/usePageTitle';
import { pad2 } from '@/lib/format';

/**
 * What has to be on a learner's machine before any course. Deliberately
 * not a course: nothing here is tracked, scored or worth XP.
 *
 * The fork comes before the requirements on purpose — somebody who
 * already has Python should be able to leave for the readiness check
 * without reading an install list they do not need.
 */
export default function Guide() {
  usePageTitle('Before you start');
  const [active, setActive] = useState(GUIDE_ORDER[0]);

  /* the contents rail follows the reader down the page */
  useEffect(() => {
    const sections = GUIDE_ORDER
      .map(key => document.getElementById(key))
      .filter((node): node is HTMLElement => Boolean(node));
    if (!sections.length) return;

    const observer = new IntersectionObserver(
      entries => {
        const visible = entries.filter(entry => entry.isIntersecting);
        if (visible.length) setActive(visible[0].target.id);
      },
      { rootMargin: '-15% 0px -70% 0px', threshold: 0 },
    );
    sections.forEach(section => observer.observe(section));
    return () => observer.disconnect();
  }, []);

  return (
    <div className="wrap">
      <header className="page-head">
        <p className="spec">student guide</p>
        <h1 className="mt-s">What you need before you start.</h1>
        <p className="lead mt-m">
          DEMLX uses a few tools throughout the learning path. Set them up once, check that
          everything works, and you are ready to learn. This is not a course and nothing here is
          scored — it is the short bit of preparation that happens before the learning starts.
        </p>

        <Link className="btn btn-link guide-skip" to="/path">
          Already ready? Go to the path <Icon name="arrow" className="arr" />
        </Link>
      </header>

      {/* two ways in, neither of them the recommended one */}
      <Reveal as="section" className="fork" aria-label="Choose your starting point">
        <article className="fork-path">
          <span className="fork-glyph" aria-hidden="true"><Icon name="spark" /></span>
          <div className="fork-body">
            <span className="spec">new to the tools</span>
            <b>Start from nothing</b>
            <span className="fork-note">
              New to the tools? We will walk you through everything, step by step.
            </span>
          </div>
          <a className="btn btn-quiet" href="#install">
            Start from nothing <Icon name="arrow" className="arr" />
          </a>
        </article>

        <article className="fork-path">
          <span className="fork-glyph" aria-hidden="true"><Icon name="terminal" /></span>
          <div className="fork-body">
            <span className="spec">already prepared</span>
            <b>Skip to the check</b>
            <span className="fork-note">
              Already have your environment ready? Check your setup and go straight to the
              learning path.
            </span>
          </div>
          <a className="btn btn-quiet" href="#ready">
            Check my setup <Icon name="arrow" className="arr" />
          </a>
        </article>
      </Reveal>

      <Reveal as="section" className="need">
        <header className="need-head">
          <h2>The whole list</h2>
          <p className="spec">four things, nothing else</p>
        </header>

        <ul className="need-grid">
          {TOOLS.map((tool, i) => (
            <li key={tool.id}>
              <span className="need-n" aria-hidden="true">{pad2(i + 1)}</span>
              <b>{tool.name}</b>
              <span className="need-note">{tool.why}</span>
              {tool.where ? <span className="need-where">{tool.where}</span> : null}
            </li>
          ))}
        </ul>

      </Reveal>

      <div className="guide-layout">
        <aside className="guide-toc">
          <p className="spec guide-toc-head">setting it up</p>
          {GUIDE_ORDER.map((key, i) => (
            <a
              key={key}
              href={`#${key}`}
              className={`guide-toc-link${active === key ? ' is-active' : ''}`}
            >
              <span className="n">{pad2(i + 1)}</span>
              {GUIDE[key].title}
            </a>
          ))}
        </aside>

        <div className="guide-main">
          {GUIDE_ORDER.map((key, i) => {
            const section = GUIDE[key];
            return (
              <Reveal as="section" className="guide-sec" key={key}>
                <header className="guide-sec-head" id={key}>
                  <span className="track-mark" aria-hidden="true">{pad2(i + 1)}</span>
                  <h2>{section.title}</h2>
                </header>

                {section.parts.map(part => (
                  <article className="guide-part" key={part.title}>
                    <h3>{part.title}</h3>
                    <GuideBlocks blocks={part.blocks} />
                    {key === 'ready' ? <EnvironmentCheck /> : null}
                  </article>
                ))}
              </Reveal>
            );
          })}

        </div>
      </div>
    </div>
  );
}
