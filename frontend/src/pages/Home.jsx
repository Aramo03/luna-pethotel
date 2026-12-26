import { useEffect, useRef, useState } from "react";
import { Link, useLocation } from "react-router-dom";
import Button from "../components/Button.jsx";
import LetterPaint from "../components/LetterPaint.jsx";
import { splitLuna } from "../components/LunaText.jsx";
import NameReveal from "../components/NameReveal.jsx";
import Photo from "../components/Photo.jsx";
import PlanStay from "../components/PlanStay.jsx";
import ReviewsSection from "../components/ReviewsSection.jsx";

const HERO_CARDS = [
  { to: "/rooms", index: 0 },
  { to: "/services", index: 1 },
  { to: "/services", index: 2 },
  { to: "/services", index: 4 },
];

export default function Home({ t }) {
  const heroRef = useRef(null);
  const bgRef = useRef(null);
  const videoRef = useRef(null);
  const [heroProgress, setHeroProgress] = useState(0);
  const { hash } = useLocation();
  const nameReveal = Math.min(1, Math.max(0, (heroProgress - 0.08) / 0.36));
  const restReveal = Math.min(1, Math.max(0, (heroProgress - 0.46) / 0.28));
  const nameRevealed = nameReveal > 0.18;
  const restOpen = restReveal > 0;
  const restRevealed = restReveal > 0.18;

  useEffect(() => {
    const video = videoRef.current;
    if (!video) return undefined;

    const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (reduceMotion) {
      video.pause();
      video.removeAttribute("autoplay");
      return undefined;
    }

    const play = () => {
      video.play().catch(() => {});
    };
    play();
    return undefined;
  }, []);

  useEffect(() => {
    const reduceMotionNow = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const hero = heroRef.current;
    const bg = bgRef.current;
    if (!hero || !bg) return undefined;
    if (reduceMotionNow) {
      setHeroProgress(1);
      hero.style.setProperty("--hero-name-reveal", "1");
      hero.style.setProperty("--hero-rest-reveal", "1");
      hero.style.setProperty("--hero-shade", "1");
      return undefined;
    }

    const onScroll = () => {
      const rect = hero.getBoundingClientRect();
      const total = Math.max(1, hero.offsetHeight - window.innerHeight);
      const scrolled = Math.min(total, Math.max(0, -rect.top));
      const progress = scrolled / total;
      setHeroProgress(progress);
      bg.style.filter = `blur(${progress * 32}px)`;
      hero.style.setProperty("--hero-name-reveal", String(Math.min(1, Math.max(0, (progress - 0.08) / 0.36))));
      hero.style.setProperty("--hero-rest-reveal", String(Math.min(1, Math.max(0, (progress - 0.46) / 0.28))));
      hero.style.setProperty("--hero-shade", String(0.18 + progress * 0.82));

      if (rect.bottom <= window.innerHeight) {
        bg.style.position = "absolute";
        bg.style.top = "auto";
        bg.style.bottom = "0";
      } else if (rect.top <= 0) {
        bg.style.position = "fixed";
        bg.style.top = "0";
        bg.style.bottom = "auto";
      } else {
        bg.style.position = "absolute";
        bg.style.top = "0";
        bg.style.bottom = "auto";
      }
    };

    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    window.addEventListener("resize", onScroll);
    return () => {
      window.removeEventListener("scroll", onScroll);
      window.removeEventListener("resize", onScroll);
    };
  }, []);

  useEffect(() => {
    if (hash !== "#reviews") return undefined;
    const scrollToReviews = () => {
      document.getElementById("reviews")?.scrollIntoView({ behavior: "smooth", block: "start" });
    };
    const first = window.setTimeout(scrollToReviews, 80);
    const second = window.setTimeout(scrollToReviews, 420);
    return () => {
      window.clearTimeout(first);
      window.clearTimeout(second);
    };
  }, [hash]);

  return (
    <>
      <section className={`home-hero ${nameRevealed ? "is-name-revealed" : ""} ${restOpen ? "is-rest-open" : ""} ${restRevealed ? "is-rest-revealed" : ""}`} ref={heroRef}>
        <div className="home-hero-bg" ref={bgRef}>
          <video
            ref={videoRef}
            className="home-hero-video"
            src="/assets/videos/hero-dogs.mp4"
            poster="/assets/photos/hero-dogs.jpg"
            autoPlay
            muted
            loop
            playsInline
            preload="auto"
            aria-label={t.heroPhotoAlt}
          />
          <div className="home-hero-shade" />
        </div>
        <div className="home-hero-content">
          <NameReveal text="Luna" className="hero-name" hoverPaint play={nameRevealed} />
          <div className="home-hero-rest">
            <LetterPaint text={t.heroLead} className="home-hero-lead" />
            <div className="home-hero-cards">
              {HERO_CARDS.map((card) => {
                const [title, text] = t.serviceItems[card.index];
                return (
                  <Link key={title} className="home-hero-card" to={card.to}>
                    <strong>{splitLuna(title)}</strong>
                    <span>{splitLuna(text)}</span>
                    <em>{t.viewDetails}</em>
                  </Link>
                );
              })}
            </div>
          </div>
        </div>
        <div className="home-hero-scroll" aria-hidden="true" />
      </section>
      <section className="stats">
        <div><strong>4.9</strong><span>{t.statRating}</span></div>
        <div><strong>500+</strong><span>{t.statPets}</span></div>
        <div><strong>24/7</strong><span>{t.statCare}</span></div>
      </section>
      <div className="divider" />
      <section className="section mist split">
        <Photo src="/assets/photos/dogs-playing.png" alt={t.experienceAlt} />
        <div>
          <div className="section-head">
            <p className="tag">{splitLuna(t.experienceTag)}</p>
            <h2>{splitLuna(t.experienceTitle)}</h2>
            <p className="body">{splitLuna(t.experienceBody)}</p>
          </div>
          <Button to="/services">{t.exploreServices}</Button>
        </div>
      </section>
      <ReviewsSection t={t} />
      <PlanStay t={t} actionTo="/contact" actionLabel={t.contactUs} />
    </>
  );
}
