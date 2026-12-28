import { useEffect, useState } from "react";
import { api } from "../api.js";
import Button from "../components/Button.jsx";
import { splitLuna } from "../components/LunaText.jsx";
import PlanStay from "../components/PlanStay.jsx";
import { localizeFaq } from "../i18n.js";

export default function Faq({ t }) {
  const [faqs, setFaqs] = useState([]);
  const [open, setOpen] = useState(0);
  const [loadState, setLoadState] = useState("loading");

  useEffect(() => {
    let active = true;
    api.faqs()
      .then((data) => { if (active) { setFaqs(data.faqs); setLoadState("ready"); } })
      .catch(() => { if (active) setLoadState("error"); });
    return () => { active = false; };
  }, []);

  const localized = faqs.map((faq, index) => localizeFaq(faq, index, t));

  return (
    <>
      <section className="intro">
        <div className="intro-copy">
          <p className="tag">{t.faqTag}</p>
          <h1 className="title">{splitLuna(t.faqTitle)}</h1>
          <p className="lead">{splitLuna(t.faqLead)}</p>
        </div>
      </section>
      <section className="section faq-layout">
        <div>
          <p className="tag" style={{ marginBottom: 16 }}>{t.beforeStay}</p>
          {loadState === "loading" && <p className="body" role="status">{t.loadingContent}</p>}
          {loadState === "error" && <p className="body" role="alert">{t.loadFailed}</p>}
          {loadState === "ready" && localized.length === 0 && <p className="body" role="status">{t.noContent}</p>}
          {localized.map((faq, index) => (
            <article className={`card faq-item ${open === index ? "open" : ""}`} key={faq.question}>
              <button type="button" className="faq-question" aria-expanded={open === index} aria-controls={`faq-answer-${index}`} onClick={() => setOpen(open === index ? -1 : index)}>
                <span>{splitLuna(faq.question)}</span>
                <img src={open === index ? "/assets/icons/minus.svg" : "/assets/icons/plus.svg"} width="18" height="18" alt="" />
              </button>
              <div className="faq-answer" id={`faq-answer-${index}`} aria-hidden={open !== index}>
                <p className="body">{splitLuna(faq.answer)}</p>
              </div>
            </article>
          ))}
        </div>
        <aside className="help-card">
          <img src="/assets/icons/phone.svg" width="24" height="24" alt="" />
          <h3>{splitLuna(t.stillQuestion)}</h3>
          <p className="body">{splitLuna(t.reachTeam)}</p>
          <p><strong>{t.phone}</strong></p>
          <Button to="/contact">{t.callTeam}</Button>
        </aside>
      </section>
      <PlanStay t={t} />
    </>
  );
}
