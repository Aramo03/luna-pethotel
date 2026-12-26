import Button from "./Button.jsx";
import { splitLuna } from "./LunaText.jsx";
import Photo from "./Photo.jsx";

export default function RoomCard({ room, viewLabel, perDay }) {
  return (
    <article className="card room-card">
      <Photo src={room.photo} alt={room.name} />
      <div className="room-body">
        <p className="tag">{splitLuna(room.eyebrow)}</p>
        <h3>{splitLuna(room.name)}</h3>
        <p className="body">{splitLuna(room.summary)}</p>
        <p className="features">{room.features}</p>
        <div className="divider" />
        <div className="room-actions">
          <strong>${room.price_usd} {perDay}</strong>
          <Button to={`/rooms/${room.slug}`}>{viewLabel}</Button>
        </div>
      </div>
    </article>
  );
}
