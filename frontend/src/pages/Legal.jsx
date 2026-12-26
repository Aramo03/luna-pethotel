import { Link } from "react-router-dom";
import { splitLuna } from "../components/LunaText.jsx";

export default function Legal({ type, t }) {
  const page = t.legal[type];
  return (
    <>
      <section className="intro">
        <div className="intro-copy">
          <p className="tag">{splitLuna(t.legalTag)}</p>
          <h1 className="title">{splitLuna(page.title)}</h1>
          <p className="lead">{splitLuna(page.intro)}</p>
        </div>
      </section>
      <section className="section legal-layout">
        <aside className="legal-nav">
          <p className="tag">{t.onThisPage}</p>
          {page.items.map(([title], index) => (
            <a href={`#section-${index + 1}`} key={title}>
              <span className="tag">0{index + 1}</span>
              {splitLuna(title)}
            </a>
          ))}
          <div className="divider" />
          <Link to="/">{t.backHome}</Link>
        </aside>
        <article className="legal-article">
          <p className="small">{splitLuna(t.legalUpdated)}</p>
          {page.items.map(([title, text], index) => (
            <section id={`section-${index + 1}`} key={title}>
              <h2><span className="tag">0{index + 1}</span>{splitLuna(title)}</h2>
              <p className="body">{splitLuna(text)}</p>
            </section>
          ))}
          <div className="legal-contact">
            <p className="small">{splitLuna(t.legalQuestions)}</p>
            <p>{t.email}</p>
          </div>
        </article>
      </section>
    </>
  );
}
