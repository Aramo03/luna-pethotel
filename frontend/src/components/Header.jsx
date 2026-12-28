import { useEffect, useRef, useState } from "react";
import { Link, NavLink, useLocation } from "react-router-dom";
import { splitLuna } from "./LunaText.jsx";
import { languages } from "../i18n.js";
import NameReveal from "./NameReveal.jsx";

const links = [
  ["/", "home"],
  ["/about", "about"],
  ["/services", "services"],
  ["/shop", "shop"],
  ["/#reviews", "reviews"],
  ["/faq", "faq"],
  ["/contact", "contact"],
  ["/booking", "booking"],
  ["/privacy", "privacy"],
  ["/terms", "terms"],
];

function isNavActive(to, pathname, hash) {
  if (to === "/#reviews") return pathname === "/" && hash === "#reviews";
  if (to === "/") return pathname === "/" && hash !== "#reviews";
  if (to === "/shop") return pathname.startsWith("/shop");
  return pathname === to;
}

function LanguageLabel({ language }) {
  return (
    <>
      <img className="lang-flag" src={`/assets/flags/${language.flag}.svg`} width="18" height="12" alt="" />
      {language.label}
    </>
  );
}

export default function Header({ lang, setLang, theme, setTheme, t }) {
  const currentLanguage = languages.find((item) => item.code === lang) ?? languages[0];
  const { pathname, hash } = useLocation();
  const isHome = pathname === "/";
  const [openLang, setOpenLang] = useState(false);
  const [openMenu, setOpenMenu] = useState(false);
  const [heroClean, setHeroClean] = useState(isHome);
  const [headerReady, setHeaderReady] = useState(!isHome);
  const menuButtonRef = useRef(null);
  const mobileNavRef = useRef(null);
  const [scrolled, setScrolled] = useState(false);
  const [overHero, setOverHero] = useState(isHome);
  const [themeSpin, setThemeSpin] = useState(false);
  const lightChrome = theme === "dark" || overHero;

  useEffect(() => {
    const onScroll = () => {
      setScrolled(window.scrollY > 8);
      if (!isHome) {
        setOverHero(false);
        setHeroClean(false);
        setHeaderReady(true);
        return;
      }
      const hero = document.querySelector(".home-hero");
      setOverHero(Boolean(hero) && hero.getBoundingClientRect().bottom > window.innerHeight);
      if (!hero || window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
        setHeroClean(false);
        setHeaderReady(true);
        return;
      }
      const total = Math.max(1, hero.offsetHeight - window.innerHeight);
      const scrolledHero = Math.min(total, Math.max(0, -hero.getBoundingClientRect().top));
      const progress = scrolledHero / total;
      setHeroClean(progress < 0.34);
      setHeaderReady(progress >= 0.42);
    };
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    window.addEventListener("resize", onScroll);
    return () => {
      window.removeEventListener("scroll", onScroll);
      window.removeEventListener("resize", onScroll);
    };
  }, [isHome]);

  useEffect(() => {
    setOpenMenu(false);
    setOpenLang(false);
  }, [pathname, hash]);

  useEffect(() => {
    if (!openMenu) return undefined;
    const linksInMenu = () => [...(mobileNavRef.current?.querySelectorAll("a") || [])];
    const focusTimer = window.setTimeout(() => linksInMenu()[0]?.focus(), 320);
    const onKeyDown = (event) => {
      if (event.key === "Escape") {
        setOpenMenu(false);
        menuButtonRef.current?.focus();
        return;
      }
      if (event.key !== "Tab") return;
      const links = linksInMenu();
      if (!links.length) return;
      if (event.shiftKey && document.activeElement === links[0]) {
        event.preventDefault();
        links[links.length - 1].focus();
      } else if (!event.shiftKey && document.activeElement === links[links.length - 1]) {
        event.preventDefault();
        links[0].focus();
      }
    };
    window.addEventListener("keydown", onKeyDown);
    return () => {
      window.clearTimeout(focusTimer);
      window.removeEventListener("keydown", onKeyDown);
    };
  }, [openMenu]);

  function toggleTheme() {
    setTheme(theme === "dark" ? "light" : "dark");
    setThemeSpin(true);
    window.setTimeout(() => setThemeSpin(false), 450);
  }

  return (
    <>
      <header className={`site-header ${scrolled ? "scrolled" : ""} ${overHero ? "over-hero" : ""} ${heroClean ? "hero-clean" : ""} ${headerReady ? "is-interactive" : ""}`}>
        <NavLink to="/" className="brand" aria-label="Luna Pet Hotel">
          <span className="brand-mark">
            <img src="/assets/icons/moon-logo.svg" width="26" height="26" alt="" />
            <span className="brand-star-fall" aria-hidden="true"><span /><span /><span /><span /></span>
          </span>
          <span className="brand-text">
            <strong><NameReveal text="Luna" /></strong>
            <span>PET HOTEL</span>
          </span>
        </NavLink>
        <nav className="nav">
          {links.map(([to, key]) => (
            <Link
              key={to}
              to={to}
              aria-current={isNavActive(to, pathname, hash) ? "page" : undefined}
              className={isNavActive(to, pathname, hash) ? "active" : ""}
            >
              <span>{splitLuna(t[key])}</span>
              <i />
            </Link>
          ))}
        </nav>
        <div className="header-tools">
          <div className="lang">
            <button type="button" aria-expanded={openLang} aria-controls="language-menu" onClick={() => setOpenLang((value) => !value)}>
              <LanguageLabel language={currentLanguage} />
              <img src={lightChrome ? "/assets/icons/down-light.svg" : "/assets/icons/down.svg"} width="13" height="13" alt="" />
            </button>
            {openLang && (
              <div className="lang-menu" id="language-menu">
                {languages.map((item) => (
                  <button
                    key={item.code}
                    type="button"
                    onClick={() => {
                      setLang(item.code);
                      setOpenLang(false);
                    }}
                  >
                    <LanguageLabel language={item} />
                  </button>
                ))}
              </div>
            )}
          </div>
          <button className={`theme-btn ${themeSpin ? "spin" : ""}`} type="button" onClick={toggleTheme} aria-label="Toggle theme">
            <svg width="17" height="17" viewBox="0 0 17 17" aria-hidden="true">
              <path
                fill={lightChrome ? "#FFFFFF" : "#FF9D5C"}
                d="M12.95 12.55A6.15 6.15 0 0 1 6.2 3.55 6.45 6.45 0 1 0 12.95 12.55Z"
              />
            </svg>
          </button>
          <button ref={menuButtonRef} className="menu-btn" type="button" onClick={() => setOpenMenu((value) => !value)} aria-label={openMenu ? t.closeMenu : t.menu} aria-expanded={openMenu} aria-controls="mobile-nav">
            <img src={lightChrome ? "/assets/icons/menu-light.svg" : "/assets/icons/menu.svg"} width="20" height="20" alt="" />
          </button>
        </div>
      </header>
      <button className={`mobile-nav-backdrop ${openMenu ? "open" : ""}`} type="button" aria-label={t.closeMenu} onClick={() => { setOpenMenu(false); menuButtonRef.current?.focus(); }} tabIndex={openMenu ? 0 : -1} />
      <nav ref={mobileNavRef} id="mobile-nav" role="dialog" aria-label={t.menu} aria-modal={openMenu ? "true" : undefined} aria-hidden={!openMenu} className={`mobile-nav ${openMenu ? "open" : ""}`}>
        {links.map(([to, key]) => (
          <Link key={to} to={to} aria-current={isNavActive(to, pathname, hash) ? "page" : undefined} onClick={() => setOpenMenu(false)}>
            {splitLuna(t[key])}
          </Link>
        ))}
      </nav>
    </>
  );
}
