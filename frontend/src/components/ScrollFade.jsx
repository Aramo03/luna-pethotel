import { useEffect } from "react";
import { useLocation } from "react-router-dom";

const SELECTOR = [
  "main section",
  "main .card",
  "main .quote-card",
  "main .featured-review",
  "main .faq-item",
  "main .help-card",
  "main .form-card",
  "main .summary",
  "main .map-card",
  "main .legal-nav",
  "main .legal-article",
  ".site-footer",
].join(", ");

function isInView(element) {
  const rect = element.getBoundingClientRect();
  return rect.top < window.innerHeight * 0.94 && rect.bottom > 40;
}

export default function ScrollFade() {
  const { pathname } = useLocation();

  useEffect(() => {
    const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (reduceMotion) {
      document.documentElement.classList.remove("scroll-fade-ready");
      return undefined;
    }

    document.documentElement.classList.add("scroll-fade-ready");

    const reveal = (element) => {
      if (isInView(element)) element.dataset.visible = "1";
    };

    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.dataset.visible = "1";
            observer.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.08, rootMargin: "0px 0px -4% 0px" }
    );

    const observeTargets = () => {
      document.querySelectorAll(SELECTOR).forEach((element, index) => {
        if (element.dataset.visible === "1") return;
        element.dataset.fade = "1";
        element.style.setProperty("--fade-delay", `${(index % 5) * 70}ms`);
        observer.observe(element);
        reveal(element);
      });
    };

    observeTargets();

    const main = document.querySelector("main");
    const mutationObserver = new MutationObserver(observeTargets);
    if (main) mutationObserver.observe(main, { childList: true, subtree: true, attributes: true, attributeFilter: ["class"] });

    const onScroll = () => {
      document.querySelectorAll("[data-fade]:not([data-visible])").forEach(reveal);
    };
    window.addEventListener("scroll", onScroll, { passive: true });

    const fallback = window.setTimeout(observeTargets, 400);

    return () => {
      observer.disconnect();
      mutationObserver.disconnect();
      window.removeEventListener("scroll", onScroll);
      window.clearTimeout(fallback);
    };
  }, [pathname]);

  return null;
}
