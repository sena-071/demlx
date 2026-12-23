import { Link } from 'react-router-dom';
import { Icon } from '@/components/ui/Icon';
import { Reveal } from '@/components/ui/Reveal';
import { usePlansCopy } from '@/data/plans';
import type { PlanCopy } from '@/data/plans';
import { contactDraft, goToContact } from '@/services/contactDraft';

/* Pricing, on the home page before the FAQ: three plans side by side on a
   wide screen, one under the other on a phone. DEMLX Pro is set apart by
   its lifted column, with a cap in the brand red, and its button.

   Sign-up and payment are not open yet. Every plan's button is a link to
   the contact section that also offers a first line for the message
   (services/contactDraft.ts); no checkout, no payment form and no sign-up
   is reachable from here. Returning learners keep their own way in: the
   line under the plans goes straight to the sign-in page. */

function Plan({ plan, includes }: { plan: PlanCopy; includes: string }) {
  const pro = plan.id === 'pro';
  const go = (e: React.MouseEvent<HTMLAnchorElement>) => {
    e.preventDefault();
    contactDraft.offer(plan.ask);
    goToContact();
  };

  return (
    <li className={`plan plan-${plan.id}`} aria-labelledby={`plan-${plan.id}`}>
      <h3 className="plan-name" id={`plan-${plan.id}`}>{plan.name}</h3>
      <p className="plan-price">
        <bdi className="plan-figure">{plan.price}</bdi>
        <span className="plan-per">{plan.per}</span>
      </p>
      <div className="plan-intro">
        <p className="plan-desc">{plan.desc}</p>
        {plan.note ? <p className="plan-note">{plan.note}</p> : null}
      </div>
      <a
        className={`btn ${pro ? 'btn-primary' : 'btn-ghost'} plan-cta`}
        href="#contact"
        onClick={go}
      >
        {plan.cta}
      </a>
      <ul className="plan-list" aria-label={`${includes}: ${plan.name}`}>
        {plan.features.map(f => (
          <li key={f.t}>
            <Icon name="check" />
            <span>
              {f.t}
              {f.fine ? <small className="plan-fine">{f.fine}</small> : null}
            </span>
          </li>
        ))}
      </ul>
    </li>
  );
}

export function PricingSection() {
  const p = usePlansCopy();

  return (
    <section className="section-tight pricing" id="pricing" aria-labelledby="pricing-head">
      <div className="wrap">
        <Reveal className="section-head pricing-head">
          <p className="spec">{p.spec}</p>
          <h2 id="pricing-head">{p.head}</h2>
          <p className="lead">{p.body}</p>
        </Reveal>

        <Reveal as="ul" className="plans mt-l">
          {p.plans.map(plan => <Plan key={plan.id} plan={plan} includes={p.includes} />)}
        </Reveal>

        <div className="plans-foot">
          <p className="plans-soon">{p.soon}</p>
          <p className="plans-member">
            {p.member} <Link to="/login">{p.signIn}</Link>
          </p>
        </div>
      </div>
    </section>
  );
}
