import { useEffect, useRef } from "react";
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

function clamp(value, min, max) {
  return Math.min(max, Math.max(min, value));
}

export default function Home({ t }) {
  const heroRef = useRef(null);
  const bgRef = useRef(null);
  const videoRef = useRef(null);
  const { hash } = useLocation();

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

    const applyProgress = (progress) => {
      const nameReveal = clamp((progress - 0.08) / 0.36, 0, 1);
      const restReveal = clamp((progress - 0.46) / 0.28, 0, 1);
      const rest = hero.querySelector(".home-hero-rest");
      const name = hero.querySelector(".hero-name");
      const content = hero.querySelector(".home-hero-content");
      const restFull = rest ? rest.scrollHeight : 0;
      const nameHeight = name ? name.getBoundingClientRect().height : 120;
      const gap = content ? parseFloat(getComputedStyle(content).rowGap || getComputedStyle(content).gap) || 28 : 28;
      const padEnd = window.innerWidth <= 700 ? 28 : 48;
      const padStart = Math.max(padEnd, (window.innerHeight - nameHeight) / 2 - gap);
      const blurRange = window.matchMedia("(max-width: 700px)").matches ? 6 : 28;
      bg.style.filter = `blur(${progress * blurRange}px)`;
      hero.style.setProperty("--hero-name-reveal", String(nameReveal));
      hero.style.setProperty("--hero-rest-reveal", String(restReveal));
      hero.style.setProperty("--hero-rest-height", `${restFull}px`);
      hero.style.setProperty(
        "--hero-pad-bottom",
        `${padEnd + (1 - restReveal) * (padStart - padEnd)}px`,
      );
      hero.style.setProperty("--hero-shade", String(0.18 + progress * 0.82));
      hero.classList.toggle("is-name-revealed", nameReveal > 0.18);
      hero.classList.toggle("is-rest-open", restReveal > 0);
      hero.classList.toggle("is-rest-revealed", restReveal > 0.92);
      document.documentElement.style.setProperty(
        "--home-header-reveal",
        String(clamp((progress - 0.34) / 0.16, 0, 1)),
      );
    };

    if (reduceMotionNow) {
      applyProgress(1);
      return undefined;
    }

    let target = 0;
    let current = 0;
    let frame = 0;
    let running = true;

    const readTarget = () => {
      const rect = hero.getBoundingClientRect();
      const total = Math.max(1, hero.offsetHeight - window.innerHeight);
      const scrolled = clamp(-rect.top, 0, total);
      target = scrolled / total;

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

    const tick = () => {
      if (!running) return;
      current += (target - current) * 0.14;
      if (Math.abs(target - current) < 0.001) current = target;
      applyProgress(current);
      frame = window.requestAnimationFrame(tick);
    };

    const onScroll = () => {
      readTarget();
    };

    readTarget();
    current = target;
    applyProgress(current);
    frame = window.requestAnimationFrame(tick);
    window.addEventListener("scroll", onScroll, { passive: true });
    window.addEventListener("resize", onScroll);
    return () => {
      running = false;
      window.cancelAnimationFrame(frame);
      window.removeEventListener("scroll", onScroll);
      window.removeEventListener("resize", onScroll);
      document.documentElement.style.removeProperty("--home-header-reveal");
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
      <section className="home-hero" ref={heroRef}>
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
          <NameReveal text="Luna" className="hero-name" hoverPaint play />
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
      <ReviewsSection t={t} />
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
      <PlanStay t={t} actionTo="/contact" actionLabel={t.contactUs} />
    </>
  );
}
