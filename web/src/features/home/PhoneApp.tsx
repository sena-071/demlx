import { BrandMark } from '@/components/ui/BrandMark';
import { WordmarkX } from '@/components/ui/Brand';
import { Icon } from '@/components/ui/Icon';
import { HERO_LESSON as L } from '@/data/heroLesson';

/**
 * The DEMLX app on the homepage phone, open on one real lesson: "What Is
 * a Data Pipeline?" (data/heroLesson.ts), rebuilt at phone scale from the
 * same tokens as the real page.
 *
 * It plays one short scene, once, after the phone lands: the page scrolls
 * from the lesson's head down to its first exercise, the lesson's own
 * solution is typed into the editor line by line, Check answer is pressed,
 * the result reads "correct" with the expected output, and the site's own
 * reward toast slides in. Every string is the real one. Under reduced
 * motion the scene simply opens on its last frame.
 *
 * Decorative: the phone is hidden from assistive technology by its parent,
 * which describes it in words instead.
 */
export function PhoneApp() {
  const EX = L.exercise;
  const progress = L.position.lesson / L.position.of;

  return (
    <div className="pl">
      <div className="pl-status">
        <span className="pl-time">9:41</span>
        <span className="pl-sys"><i className="pl-sig" /><i className="pl-batt" /></span>
      </div>
      <span className="pl-island"><i className="pl-lens" /></span>

      <header className="pl-bar">
        <span className="pl-brand">
          <BrandMark className="pl-mark" />
          <span className="pl-word">DEML<WordmarkX className="pl-wx" /></span>
        </span>
        <span className="pl-bar-end">
          <span className="pl-ibtn"><Icon name="search" /></span>
          <span className="pl-ibtn pl-bell"><Icon name="bell" /><b /></span>
          <span className="pl-avatar"><Icon name="profile" /></span>
        </span>
      </header>

      <div className="pl-stack">
        <div className="pl-read"><i /></div>
        <div className="pl-view">
          <div className="pl-scroll is-lesson">
            <div className="pl-course">
              <span className="pl-back"><Icon name="chevronL" />{L.course}</span>
              <div className="pl-prog"><i style={{ width: `${Math.max(progress, 0.06) * 100}%` }} /></div>
              <span className="pl-spec">{L.position.lesson} of {L.position.of} items done</span>
            </div>

            <p className="pl-spec pl-mod"><span className="pl-idx">{L.module.index}</span> {L.module.title}</p>
            <h1 className="pl-title">{L.title}</h1>
            <div className="pl-specrow">
              <span className="pl-spec"><Icon name="book" />lesson {L.position.lesson} of {L.position.of}</span>
              <span className="pl-sep" />
              <span className="pl-spec"><Icon name="code" />{L.exercises} exercises</span>
            </div>

            <section className="pl-obj">
              <p className="pl-obj-h"><Icon name="target" />By the end of this lesson</p>
              <ul>{L.objectives.map((o) => <li key={o}>{o}</li>)}</ul>
            </section>

            <p className="pl-p">{L.intro}</p>

            <section className="pl-ex">
              <div className="pl-ex-head">
                <span className="pl-tag">exercise</span>
                <span className="pl-ex-t">{EX.title}</span>
              </div>
              <div className="pl-ex-body">
                <p className="pl-ex-ins">{EX.instructions}</p>
                <div className="pl-editor">
                  <div className="pl-editor-bar"><span>python</span><span>your answer</span></div>
                  <pre className="pl-typed">
                    {EX.solution.map((line, i) => (
                      <span
                        className="pl-ln"
                        key={line}
                        style={{ ['--i' as string]: i, ['--n' as string]: Math.max(line.length, 1) }}
                      >
                        {line}
                        {/* the caret rides at the end of the last line: hidden by the
                            typing clip until the line is complete, then it blinks */}
                        {i === EX.solution.length - 1 ? <i className="pl-caret" /> : null}
                      </span>
                    ))}
                  </pre>
                </div>
                <div className="pl-actions">
                  <span className="pl-btn">Check answer</span>
                  <span className="pl-btn is-quiet">Reset</span>
                </div>
                <div className="pl-out">
                  <div className="pl-out-bar">{EX.resultTitle}</div>
                  <pre>{EX.expected}</pre>
                </div>
              </div>
            </section>

            {/* the lesson navigation, as the real page ends */}
            <nav className="pl-lnav">
              <span className="pl-lnav-next"><span className="pl-lnav-dir">next &rarr;</span><span className="pl-lnav-t">{L.nav.next}</span></span>
            </nav>
          </div>
        </div>
        <div className="pl-toast"><Icon name="ok" />{EX.toast}</div>
      </div>

      <i className="pl-home" />
    </div>
  );
}
