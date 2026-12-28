import Button from "../components/Button.jsx";
import { splitLuna } from "../components/LunaText.jsx";
import Photo from "../components/Photo.jsx";

const promiseIcons = [
  "/assets/icons/shield.svg",
  "/assets/icons/heart-team.svg",
  "/assets/icons/clock.svg",
];

const daytimeIcons = [
  "/assets/icons/sun.svg",
  "/assets/icons/walk.svg",
  "/assets/icons/ball.svg",
  "/assets/icons/bowl.svg",
];

const eveningIcons = [
  "/assets/icons/spark-care.svg",
  "/assets/icons/bowl.svg",
  "/assets/icons/moon-night.svg",
];

const daytimeTimes = ["08:00", "09:30", "11:00", "13:00"];
const eveningTimes = ["16:00", "19:00", "21:00"];

export default function About({ t }) {
  return (
    <>
      <section className="hero">
        <div className="hero-copy">
          <p className="tag">{t.aboutTag}</p>
          <h1>
            <span>{splitLuna(t.aboutLine1)}</span>
            <span>{splitLuna(t.aboutLine2)}</span>
          </h1>
          <p className="lead">{splitLuna(t.aboutLead)}</p>
          <p className="features">{splitLuna(t.aboutYears)}</p>
        </div>
        <Photo src="/assets/photos/vip-suite.png" alt={t.aboutPhotoAlt} height={360} loading="eager" />
      </section>
      <section className="section">
        <div className="section-head">
          <p className="tag">{t.careTag}</p>
          <h2>{splitLuna(t.careTitle)}</h2>
        </div>
        <div className="promise-grid">
          {t.promises.map(([title, text], index) => (
            <article className="card" key={title}>
              <div className="icon-bubble"><img src={promiseIcons[index]} width="19" height="19" alt="" /></div>
              <h3>{splitLuna(title)}</h3>
              <p className="body">{splitLuna(text)}</p>
            </article>
          ))}
        </div>
      </section>
      <section className="section mist">
        <div className="section-head">
          <p className="tag">{splitLuna(t.dayTag)}</p>
          <h2>{splitLuna(t.dayTitle)}</h2>
          <p className="body">{splitLuna(t.dayBody)}</p>
        </div>
        <div className="schedule">
          <div>
            {t.daytime.map((label, index) => (
              <div className="schedule-item" key={label}>
                <img src={daytimeIcons[index]} width="21" height="21" alt="" />
                <span>{daytimeTimes[index]} {label}</span>
              </div>
            ))}
          </div>
          <div>
            {t.evening.map((label, index) => (
              <div className="schedule-item" key={label}>
                <img src={eveningIcons[index]} width="21" height="21" alt="" />
                <span>{eveningTimes[index]} {label}</span>
              </div>
            ))}
          </div>
        </div>
        <div className="cta" style={{ padding: "48px 0 0", background: "transparent" }}>
          <div>
            <p className="tag">{t.visitTag}</p>
            <h2>{splitLuna(t.visitTitle)}</h2>
            <p className="body">{splitLuna(t.visitBody)}</p>
          </div>
          <Button to="/contact">{t.arrangeVisit}</Button>
        </div>
      </section>
    </>
  );
}
