import Button from "../components/Button.jsx";
import { splitLuna } from "../components/LunaText.jsx";
import Photo from "../components/Photo.jsx";
import PlanStay from "../components/PlanStay.jsx";

const serviceIcons = [
  "/assets/icons/home.svg",
  "/assets/icons/walk.svg",
  "/assets/icons/spark-care.svg",
  "/assets/icons/bowl.svg",
  "/assets/icons/ball.svg",
  "/assets/icons/medical.svg",
];

export default function Services({ t }) {
  return (
    <>
      <section className="hero">
        <div className="hero-copy">
          <p className="tag">{t.servicesTag}</p>
          <h1>
            <span>{splitLuna(t.servicesLine1)}</span>
            <span>{splitLuna(t.servicesLine2)}</span>
          </h1>
          <p className="lead">{splitLuna(t.servicesLead)}</p>
        </div>
        <Photo src="/assets/photos/grooming.png" alt={t.groomingAlt} height={320} loading="eager" />
      </section>
      <section className="section">
        <div className="section-head">
          <p className="tag">{t.essentialsTag}</p>
          <h2>{splitLuna(t.essentialsTitle)}</h2>
        </div>
        <div className="service-grid">
          {t.serviceItems.map(([title, text], index) => (
            <article className="card" key={title}>
              <div className="rooms-head">
                <div className="icon-bubble"><img src={serviceIcons[index]} width="19" height="19" alt="" /></div>
                <p className="tag">0{index + 1}</p>
              </div>
              <h3>{splitLuna(title)}</h3>
              <p className="body">{splitLuna(text)}</p>
            </article>
          ))}
        </div>
      </section>
      <section className="section mist split">
        <Photo src="/assets/photos/dogs-playing.png" alt={t.servicesPlayAlt} />
        <div>
          <div className="section-head">
            <p className="tag">{splitLuna(t.experienceTag)}</p>
            <h2>{splitLuna(t.experienceTitle)}</h2>
            <p className="body">{splitLuna(t.servicesExperienceBody)}</p>
          </div>
          <Button to="/about">{splitLuna(t.exploreDay)}</Button>
        </div>
      </section>
      <PlanStay t={t} actionTo="/contact" actionLabel={t.contactUs} />
    </>
  );
}
