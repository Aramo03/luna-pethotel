import Button from "../components/Button.jsx";
import { splitLuna } from "../components/LunaText.jsx";

const mapsDirectionsUrl = "https://www.google.com/maps/dir/?api=1&destination=32%20Gr.%20Lusavorich%20St%2C%20Vanadzor";
const mapEmbedUrl = "https://maps.google.com/maps?q=32%20Gr.%20Lusavorich%20St%2C%20Vanadzor&z=17&output=embed";

export default function Contact({ t }) {
  return (
    <>
      <section className="intro">
        <div className="intro-copy">
          <p className="tag">{splitLuna(t.visitLuna)}</p>
          <h1 className="title">{splitLuna(t.contactTitle)}</h1>
          <p className="lead">{splitLuna(t.contactLead)}</p>
        </div>
      </section>
      <section className="section contact-layout">
        <div>
          <div className="open-pill">
            <img src="/assets/icons/clock-contact.svg" width="14" height="14" alt="" />
            {t.open247}
          </div>
          <h3 style={{ margin: "16px 0" }}>{splitLuna(t.sayHello)}</h3>
          <div className="contact-row">
            <div className="icon-bubble"><img src="/assets/icons/pin.svg" width="19" height="19" alt="" /></div>
            <div><p className="tag">{t.visitUs}</p><p><a href={mapsDirectionsUrl} target="_blank" rel="noreferrer">{t.address}</a></p></div>
          </div>
          <div className="contact-row">
            <div className="icon-bubble"><img src="/assets/icons/phone-contact.svg" width="19" height="19" alt="" /></div>
            <div><p className="tag">{t.callUs}</p><p>{t.phone}</p></div>
          </div>
          <div className="contact-row">
            <div className="icon-bubble"><img src="/assets/icons/mail.svg" width="19" height="19" alt="" /></div>
            <div><p className="tag">{t.emailUs}</p><p>{t.email}</p></div>
          </div>
          <div style={{ marginTop: 18 }}>
            <Button variant="primary" href={mapsDirectionsUrl}>
              {t.directions}
            </Button>
          </div>
        </div>
        <div className="map-card">
          <div className="map-stage">
            <iframe
              className="map-frame"
              title={t.mapTitle}
              src={mapEmbedUrl}
              loading="lazy"
              referrerPolicy="no-referrer-when-downgrade"
              allowFullScreen
            />
          </div>
          <div className="map-credit">
            <strong>{t.mapTitle}</strong>
            <span>© Google Maps</span>
          </div>
        </div>
      </section>
      <section className="cta">
        <div>
          <p className="tag">{t.beforeVisit}</p>
          <h2>{splitLuna(t.firstStay)}</h2>
          <p className="body">{splitLuna(t.firstStayBody)}</p>
        </div>
        <Button to="/faq">{t.readFaq}</Button>
      </section>
    </>
  );
}
