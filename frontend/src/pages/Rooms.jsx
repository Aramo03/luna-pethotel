import { useEffect, useState } from "react";
import { api } from "../api.js";
import Button from "../components/Button.jsx";
import { splitLuna } from "../components/LunaText.jsx";
import Photo from "../components/Photo.jsx";
import PlanStay from "../components/PlanStay.jsx";
import RoomCard from "../components/RoomCard.jsx";
import { localizeRoom } from "../i18n.js";

export default function Rooms({ t }) {
  const [rooms, setRooms] = useState([]);

  useEffect(() => {
    api.rooms().then((data) => setRooms(data.rooms)).catch(() => setRooms([]));
  }, []);

  return (
    <>
      <section className="intro">
        <div className="intro-copy">
          <p className="tag">{splitLuna(t.roomsTag)}</p>
          <h1 className="title">{splitLuna(t.roomsTitle)}</h1>
          <p className="lead">{splitLuna(t.roomsLead)}</p>
        </div>
      </section>
      <section className="section">
        <div className="rooms-head">
          <p className="tag">{t.stayCollection}</p>
          <p className="tag" style={{ color: "var(--leaf)" }}>{t.roomsCount}</p>
        </div>
        <div className="room-grid">
          {rooms.map((room) => (
            <RoomCard
              key={room.slug}
              room={localizeRoom(room, t)}
              viewLabel={t.viewDetails}
              perDay={t.perDay}
            />
          ))}
        </div>
        <p className="small" style={{ marginTop: 20 }}>{splitLuna(t.ratesNote)}</p>
      </section>
      <section className="section sand split">
        <Photo src="/assets/photos/vip-suite.png" alt={t.restAlt} />
        <div>
          <div className="section-head">
            <p className="tag">{splitLuna(t.restTag)}</p>
            <h2>{splitLuna(t.restTitle)}</h2>
          </div>
          <div className="checks">
            {t.restChecks.map((item) => (
              <div className="check" key={item}>
                <img src="/assets/icons/check.svg" width="17" height="17" alt="" />
                <span>{splitLuna(item)}</span>
              </div>
            ))}
          </div>
          <div style={{ marginTop: 18 }}>
            <Button to="/services">{t.seeIncluded}</Button>
          </div>
        </div>
      </section>
      <PlanStay t={t} />
    </>
  );
}
