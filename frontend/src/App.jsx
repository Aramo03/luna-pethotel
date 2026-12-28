import { useEffect, useMemo, useState } from "react";
import { Navigate, Route, Routes, useLocation } from "react-router-dom";
import Footer from "./components/Footer.jsx";
import Header from "./components/Header.jsx";
import ScrollFade from "./components/ScrollFade.jsx";
import { copy } from "./i18n.js";
import About from "./pages/About.jsx";
import Booking from "./pages/Booking.jsx";
import Contact from "./pages/Contact.jsx";
import Faq from "./pages/Faq.jsx";
import Home from "./pages/Home.jsx";
import Legal from "./pages/Legal.jsx";
import RoomDetails from "./pages/RoomDetails.jsx";
import Rooms from "./pages/Rooms.jsx";
import Services from "./pages/Services.jsx";
import Shop from "./pages/Shop.jsx";
import ProductDetails from "./pages/ProductDetails.jsx";

export default function App() {
  const [lang, setLang] = useState(() => localStorage.getItem("luna-lang") || "en");
  const [theme, setTheme] = useState(() => localStorage.getItem("luna-theme") || "light");
  const t = useMemo(() => copy[lang] || copy.en, [lang]);
  const { pathname } = useLocation();

  useEffect(() => {
    localStorage.setItem("luna-lang", lang);
    document.documentElement.lang = lang;
  }, [lang]);

  useEffect(() => {
    localStorage.setItem("luna-theme", theme);
    document.documentElement.dataset.theme = theme;
  }, [theme]);

  useEffect(() => {
    if (!window.location.hash) window.scrollTo({ top: 0, left: 0 });
  }, [pathname]);

  return (
    <div className={`page ${pathname === "/" ? "page-home" : ""}`}>
      <ScrollFade />
      <Header lang={lang} setLang={setLang} theme={theme} setTheme={setTheme} t={t} />
      <main className="page-main" key={pathname}>
        <Routes>
          <Route path="/" element={<Home t={t} />} />
          <Route path="/about" element={<About t={t} />} />
          <Route path="/rooms" element={<Rooms t={t} />} />
          <Route path="/rooms/:slug" element={<RoomDetails t={t} />} />
          <Route path="/services" element={<Services t={t} />} />
          <Route path="/shop" element={<Shop t={t} />} />
          <Route path="/shop/:id" element={<ProductDetails t={t} />} />
          <Route path="/reviews" element={<Navigate to="/#reviews" replace />} />
          <Route path="/faq" element={<Faq t={t} />} />
          <Route path="/booking" element={<Booking t={t} />} />
          <Route path="/contact" element={<Contact t={t} />} />
          <Route path="/privacy" element={<Legal type="privacy" t={t} />} />
          <Route path="/terms" element={<Legal type="terms" t={t} />} />
        </Routes>
      </main>
      <Footer t={t} />
    </div>
  );
}
