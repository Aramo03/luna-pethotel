import { useEffect, useState } from "react";
import { api, formatAmd } from "../api.js";
import Button from "../components/Button.jsx";
import { splitLuna } from "../components/LunaText.jsx";

const PICKUP_SLUG = "pet-taxi";
const SERVICE_SLUGS = [
  "comfortable-boarding",
  "daily-walks",
  "grooming-spa",
  "healthy-meals",
  "play-social-time",
  "veterinary-support",
];

const empty = {
  check_in: "",
  check_out: "",
  service: "",
  pickup_requested: null,
  owner_name: "",
  phone: "",
  email: "",
  pet_name: "",
  pet_type: "",
  extras: [],
  notes: "",
};

export default function Booking({ t }) {
  const [extras, setExtras] = useState([]);
  const [form, setForm] = useState(empty);
  const [status, setStatus] = useState("");
  const [extrasState, setExtrasState] = useState("loading");

  useEffect(() => {
    let active = true;
    api.extras().then((data) => {
      if (active) { setExtras(data.extras); setExtrasState("ready"); }
    }).catch(() => { if (active) setExtrasState("error"); });
    return () => { active = false; };
  }, []);

  const pickup = extras.find((item) => item.slug === PICKUP_SLUG);
  const otherExtras = extras.filter((item) => item.slug !== PICKUP_SLUG);
  const pickupFee = pickup && form.pickup_requested ? pickup.price_amd : 0;
  const serviceIndex = SERVICE_SLUGS.indexOf(form.service);
  const serviceName = serviceIndex >= 0 ? t.serviceItems[serviceIndex][0] : "";
  const nights = form.check_in && form.check_out
    ? Math.max(0, (new Date(form.check_out) - new Date(form.check_in)) / 86400000)
    : 0;
  const extrasTotal = otherExtras
    .filter((item) => form.extras.includes(item.slug))
    .reduce((sum, item) => sum + item.price_amd, 0);
  const total = extrasTotal + pickupFee;
  const today = new Date();
  const minDate = `${today.getFullYear()}-${String(today.getMonth() + 1).padStart(2, "0")}-${String(today.getDate()).padStart(2, "0")}`;
  const minCheckout = form.check_in
    ? new Date(new Date(`${form.check_in}T12:00:00`).getTime() + 86400000).toISOString().slice(0, 10)
    : minDate;

  function update(field, value) {
    setForm((current) => ({ ...current, [field]: value }));
  }

  function toggleExtra(slug) {
    setForm((current) => ({
      ...current,
      extras: current.extras.includes(slug)
        ? current.extras.filter((item) => item !== slug)
        : [...current.extras, slug],
    }));
  }

  async function submit(event) {
    event.preventDefault();
    setStatus("");
    try {
      const result = await api.book(form);
      setStatus(t.requestReceived.replace("{total}", formatAmd(result.estimated_total_amd)));
      setForm(empty);
    } catch (error) {
      setStatus(error.message);
    }
  }

  return (
    <>
      <section className="intro">
        <div className="intro-copy">
          <p className="tag">{t.bookingTag}</p>
          <h1 className="title">{splitLuna(t.bookingTitle)}</h1>
          <p className="lead">{splitLuna(t.bookingLead)}</p>
        </div>
      </section>
      <section className="section booking-layout">
        <form className="form-card" onSubmit={submit}>
          <div>
            <p className="tag">{t.stayDetails}</p>
            <div className="form-grid" style={{ marginTop: 16 }}>
              <label>{t.checkIn}<input type="date" min={minDate} required value={form.check_in} onChange={(e) => update("check_in", e.target.value)} /></label>
              <label>{t.checkOut}<input type="date" min={minCheckout} required value={form.check_out} onChange={(e) => update("check_out", e.target.value)} /></label>
            </div>
            <label style={{ marginTop: 16 }}>{t.serviceType}
              <select required value={form.service} onChange={(e) => update("service", e.target.value)}>
                <option value="">{t.selectService}</option>
                {t.serviceItems.map(([title], index) => (
                  <option key={SERVICE_SLUGS[index]} value={SERVICE_SLUGS[index]}>
                    {index + 1}) {title}
                  </option>
                ))}
              </select>
            </label>
            <fieldset className="pickup-choice">
              <legend>{splitLuna(t.pickupQuestion)} *</legend>
              {extrasState === "error" && <p className="small" role="status">{t.loadFailed}</p>}
              <div className="extras">
                <label className="extra">
                  <input
                    type="radio" name="pickup_requested" value="yes" required disabled={!pickup}
                    checked={form.pickup_requested === true}
                    onChange={() => update("pickup_requested", true)}
                  />
                  <span>
                    {t.pickupYes}
                    <span className="small">
                      {pickup ? t.pickupPrice.replace("{fee}", formatAmd(pickup.price_amd)) : t.pickupUnavailable}
                    </span>
                  </span>
                </label>
                <label className="extra">
                  <input
                    type="radio" name="pickup_requested" value="no" required
                    checked={form.pickup_requested === false}
                    onChange={() => update("pickup_requested", false)}
                  />
                  <span>{t.pickupNo}<span className="small">{t.selfDropoff}</span></span>
                </label>
              </div>
            </fieldset>
          </div>
          <div>
            <p className="tag">{splitLuna(t.ownerPet)}</p>
            <div className="form-grid" style={{ marginTop: 16 }}>
              <label>{t.ownerName}<input required placeholder={t.ownerPlaceholder} value={form.owner_name} onChange={(e) => update("owner_name", e.target.value)} /></label>
              <label>{t.phoneLabel}<input required placeholder="+374 00 00 00 00" value={form.phone} onChange={(e) => update("phone", e.target.value)} /></label>
              <label>{t.emailLabel}<input required type="email" placeholder="name@example.com" value={form.email} onChange={(e) => update("email", e.target.value)} /></label>
              <label>{t.petName}<input required placeholder={t.petPlaceholder} value={form.pet_name} onChange={(e) => update("pet_name", e.target.value)} /></label>
              <label>{t.petType}
                <select required value={form.pet_type} onChange={(e) => update("pet_type", e.target.value)}>
                  <option value="">{t.selectPet}</option>
                  <option value="Dog">{t.petDog}</option>
                  <option value="Cat">{t.petCat}</option>
                  <option value="Other">{t.petOther}</option>
                </select>
              </label>
            </div>
          </div>
          <div>
            <p className="tag">{t.extraServices}</p>
            <div className="extras" style={{ marginTop: 16 }}>
              {otherExtras.map((extra) => (
                <label className="extra" key={extra.slug}>
                  <input type="checkbox" checked={form.extras.includes(extra.slug)} onChange={() => toggleExtra(extra.slug)} />
                  <span>{splitLuna(t.extras[extra.slug] || extra.name)}<br />+ {formatAmd(extra.price_amd)}</span>
                </label>
              ))}
            </div>
            <label style={{ marginTop: 16 }}>{t.specialNotes}
              <textarea placeholder={t.notesPlaceholder} value={form.notes} onChange={(e) => update("notes", e.target.value)} />
            </label>
          </div>
          <Button type="submit" variant="primary">{t.requestBooking}</Button>
          <p className="small">{splitLuna(t.bookingNote)}</p>
          {status && <p className="notice">{status}</p>}
        </form>
        <aside>
          <div className="summary">
            <p className="tag">{t.yourStay}</p>
            <h3>{splitLuna(t.bookingSummary)}</h3>
            <p className="small">{splitLuna(t.summaryHint)}</p>
            <div className="summary-row"><span>{t.nights}</span><strong>{nights || "—"}</strong></div>
            <div className="summary-row"><span>{t.serviceLabel}</span><strong>{serviceName ? splitLuna(serviceName) : "—"}</strong></div>
            <div className="summary-row">
              <span>{splitLuna(t.extras[PICKUP_SLUG])}</span>
              <strong>{form.pickup_requested === null ? "—" : formatAmd(pickupFee)}</strong>
            </div>
            <div className="summary-row"><span>{t.extrasLabel}</span><strong>{formatAmd(extrasTotal)}</strong></div>
            <div className="summary-row" aria-live="polite" aria-atomic="true"><span>{t.estimatedTotal}</span><strong>{total ? formatAmd(total) : "—"}</strong></div>
          </div>
          <div className="help-card" style={{ marginTop: 16 }}>
            <img src="/assets/icons/phone-help.svg" width="21" height="21" alt="" />
            <h3>{splitLuna(t.needHand)}</h3>
            <p>{splitLuna(t.openHours)}</p>
          </div>
        </aside>
      </section>
    </>
  );
}
