import Button from "./Button.jsx";
import { splitLuna } from "./LunaText.jsx";

export default function PlanStay({ t, actionTo, actionLabel }) {
  return (
    <section className="cta">
      <div>
        <p className="tag">{t.ctaTag}</p>
        <h2>{splitLuna(t.ctaTitle)}</h2>
        <p className="body">{splitLuna(t.ctaBody)}</p>
      </div>
      {actionTo ? <Button to={actionTo}>{actionLabel}</Button> : null}
    </section>
  );
}
