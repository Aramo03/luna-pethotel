import { Link } from "react-router-dom";
import { splitLuna } from "./LunaText.jsx";

export default function Footer({ t }) {
  return (
    <footer className="site-footer">
      <div className="footer-grid">
        <div className="footer-brand">
          <Link to="/" className="brand">
            <span className="brand-mark">
              <img src="/assets/icons/moon-footer.svg" width="26" height="26" alt="" />
              <span className="brand-star-fall" aria-hidden="true"><span /><span /><span /><span /></span>
            </span>
            <span className="brand-text">
              <strong>Luna</strong>
              <span>PET HOTEL</span>
            </span>
          </Link>
          <p className="small">{splitLuna(t.footerBlurb)}</p>
        </div>
        <div className="footer-links">
          <div>
            <h4>{t.footerExplore}</h4>
            <Link to="/about">{t.about}</Link>
            <Link to="/services">{t.services}</Link>
            <Link to="/shop">{t.shop}</Link>
          </div>
          <div>
            <h4>{t.footerPlan}</h4>
            <Link to="/#reviews">{t.reviews}</Link>
            <Link to="/faq">{t.faq}</Link>
            <Link to="/booking">{t.booking}</Link>
            <Link to="/contact">{t.contact}</Link>
          </div>
        </div>
        <div className="footer-contact">
          <h4>{t.footerContact}</h4>
          <p>{t.address}</p>
          <p>{t.phone}</p>
          <p>{t.email}</p>
        </div>
      </div>
      <div className="footer-bottom">
        <span>{splitLuna(t.footerRights)}</span>
        <span>
          <Link to="/privacy">{t.privacy}</Link>
          {" · "}
          <Link to="/terms">{splitLuna(t.terms)}</Link>
        </span>
      </div>
    </footer>
  );
}
