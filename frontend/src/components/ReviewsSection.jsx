import { useEffect, useMemo, useRef, useState } from "react";
import { api } from "../api.js";
import { localizeReview } from "../i18n.js";
import { splitLuna } from "./LunaText.jsx";

function clamp(value, min, max) {
  return Math.min(max, Math.max(min, value));
}

export default function ReviewsSection({ t }) {
  const stageRef = useRef(null);
  const [reviews, setReviews] = useState([]);
  const [progress, setProgress] = useState(0);
  const [loadState, setLoadState] = useState("loading");

  useEffect(() => {
    let active = true;
    api.reviews()
      .then((data) => { if (active) { setReviews(data.reviews); setLoadState("ready"); } })
      .catch(() => { if (active) setLoadState("error"); });
    return () => { active = false; };
  }, []);

  const localized = useMemo(
    () => reviews.map((item) => localizeReview(item, t)),
    [reviews, t],
  );
  const count = localized.length;
  const rawIndex = count > 1 ? progress * (count - 1) : 0;
  const activeIndex = count ? clamp(Math.round(rawIndex), 0, count - 1) : 0;
  const active = localized[activeIndex];

  useEffect(() => {
    const stage = stageRef.current;
    if (!stage || count < 2) {
      setProgress(0);
      return undefined;
    }

    const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (reduceMotion) {
      setProgress(0);
      return undefined;
    }

    let target = 0;
    let current = 0;
    let frame = 0;
    let running = true;

    const readTarget = () => {
      const rect = stage.getBoundingClientRect();
      const total = Math.max(1, stage.offsetHeight - window.innerHeight);
      const scrolled = clamp(-rect.top, 0, total);
      target = scrolled / total;
      const leave = clamp((window.innerHeight - rect.bottom) / 220, 0, 1);
      stage.style.setProperty("--reviews-leave", String(1 - leave));
    };

    const tick = () => {
      if (!running) return;
      current += (target - current) * 0.16;
      if (Math.abs(target - current) < 0.001) current = target;
      setProgress(current);
      frame = window.requestAnimationFrame(tick);
    };

    const onScroll = () => {
      readTarget();
    };

    readTarget();
    current = target;
    setProgress(current);
    frame = window.requestAnimationFrame(tick);
    window.addEventListener("scroll", onScroll, { passive: true });
    window.addEventListener("resize", onScroll);
    return () => {
      running = false;
      window.cancelAnimationFrame(frame);
      window.removeEventListener("scroll", onScroll);
      window.removeEventListener("resize", onScroll);
    };
  }, [count]);

  function goTo(index) {
    const stage = stageRef.current;
    if (!stage || count < 2) return;
    const next = clamp(index, 0, count - 1);
    const total = Math.max(1, stage.offsetHeight - window.innerHeight);
    const stageTop = stage.getBoundingClientRect().top + window.scrollY;
    window.scrollTo({ top: stageTop + (next / (count - 1)) * total, behavior: "smooth" });
  }

  return (
    <div id="reviews" className="reviews-home">
      <section className="section reviews-intro">
        <div className="section-head">
          <p className="tag">{t.storiesTag}</p>
          <h2>{splitLuna(t.storiesTitle)}</h2>
          <p className="body">{splitLuna(t.reviewsLead)}</p>
        </div>
      </section>
      <section
        className="reviews-stage"
        ref={stageRef}
        style={{ "--review-count": Math.max(count, 1) }}
      >
        <div className="reviews-sticky">
          {!active && <p className="body reviews-empty" role={loadState === "error" ? "alert" : "status"}>{loadState === "loading" ? t.loadingContent : loadState === "error" ? t.loadFailed : t.noContent}</p>}
          <div className="reviews-copy reviews-copy-left">
            {active && (
              <>
                <h3 className="reviews-name">{active.owner_name}</h3>
                <p className="reviews-quote">{splitLuna(active.quote)}</p>
                <button
                  className="reviews-arrow"
                  type="button"
                  onClick={() => goTo(activeIndex + 1)}
                  aria-label={t.moreParents}
                  disabled={activeIndex >= count - 1}
                >
                  →
                </button>
              </>
            )}
          </div>

          <div className="reviews-portraits">
            {localized.map((review, index) => {
              const dist = index - rawIndex;
              const abs = Math.abs(dist);
              const scale = 1 - Math.min(1.15, abs) * 0.5;
              const gray = Math.min(1, abs * 1.2);
              const opacity = abs > 1.45 ? 0 : 1;
              return (
                <button
                  key={review.owner_name}
                  className={`review-portrait ${index === activeIndex ? "is-active" : ""}`}
                  type="button"
                  onClick={() => goTo(index)}
                  style={{
                    "--portrait-dist": String(dist),
                    "--portrait-scale": String(scale),
                    "--portrait-gray": String(gray),
                    "--portrait-opacity": String(opacity),
                    zIndex: Math.round(20 - abs * 8),
                  }}
                  aria-label={review.owner_name}
                  aria-current={index === activeIndex ? "true" : undefined}
                >
                  <img src={review.photo} alt={review.owner_name} />
                </button>
              );
            })}
          </div>

          <div className="reviews-copy reviews-copy-right">
            {active && (
              <>
                <p>{active.pet_label}</p>
                <p>{t.ratingTag}</p>
                <p>{t.storiesTag}</p>
              </>
            )}
          </div>
        </div>
      </section>
    </div>
  );
}
