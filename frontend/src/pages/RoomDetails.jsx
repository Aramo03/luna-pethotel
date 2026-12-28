import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api } from "../api.js";
import Button from "../components/Button.jsx";
import { splitLuna } from "../components/LunaText.jsx";
import Photo from "../components/Photo.jsx";
import { localizeRoom } from "../i18n.js";

export default function RoomDetails({ t }) {
  const { slug } = useParams();
  const [room, setRoom] = useState(null);
  const [loadState, setLoadState] = useState("loading");

  useEffect(() => {
    let active = true;
    setRoom(null);
    setLoadState("loading");
    api.room(slug)
      .then((data) => { if (active) { setRoom(data); setLoadState("ready"); } })
      .catch(() => { if (active) setLoadState("error"); });
    return () => { active = false; };
  }, [slug]);

  if (!room) {
    return <section className="section"><p className="body" role={loadState === "error" ? "alert" : "status"}>{loadState === "loading" ? t.loadingRoom : t.loadFailed}</p></section>;
  }

  const localized = localizeRoom(room, t);

  return (
    <>
      <p className="small" style={{ padding: "16px 80px 0" }}>
        <Link to="/">{t.home}</Link> / <Link to="/rooms">{splitLuna(localized.name)}</Link>
      </p>
      <section className="hero">
        <div className="hero-copy">
          <p className="tag">{splitLuna(t.roomsTag)}</p>
          <h1 className="title">{splitLuna(localized.name)}</h1>
          <p className="lead">{splitLuna(localized.detail_intro)}</p>
          <Button to="/about">{t.askSuite}</Button>
        </div>
        <Photo src={localized.photo} alt={localized.name} height={360} loading="eager" />
      </section>
      <section className="section">
        <div className="section-head">
          <p className="tag">{splitLuna(t.detailTag)}</p>
          <h2>{splitLuna(t.detailTitle)}</h2>
          <p className="body">{splitLuna(t.detailBody)}</p>
        </div>
        <div className="detail-grid">
          {t.detailItems.map(([title, text], index) => (
            <article className="card" key={title}>
              <p className="tag">0{index + 1}</p>
              <h3>{splitLuna(title)}</h3>
              <p className="body">{splitLuna(text)}</p>
            </article>
          ))}
        </div>
      </section>
      <section className="section mist split">
        <Photo src="/assets/photos/dogs-playing.png" alt={t.playAlt} />
        <div>
          <div className="section-head">
            <p className="tag">{splitLuna(t.dayTag)}</p>
            <h2>{splitLuna(t.rhythmTitle)}</h2>
            <p className="body">{splitLuna(t.rhythmBody)}</p>
          </div>
          <Button to="/services">{t.exploreServices}</Button>
        </div>
      </section>
      <section className="cta">
        <div>
          <p className="tag">{t.beforeVisit}</p>
          <h2>{splitLuna(t.planStayTitle)}</h2>
          <p className="body">{splitLuna(t.planStayBody.replace("{room}", localized.name))}</p>
        </div>
        <Button to="/contact">{splitLuna(t.contactTeam)}</Button>
      </section>
    </>
  );
}
