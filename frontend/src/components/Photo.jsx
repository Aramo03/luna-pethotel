import { useEffect, useRef } from "react";

const MAX_TILT = 6;
const BACK_Z = -8;
const HOVER_SCALE = 0.96;
const FOLLOW = 0.12;
const RETURN = 0.1;
const STOP = 0.02;

function canTilt() {
  return window.matchMedia("(hover: hover) and (pointer: fine)").matches
    && !window.matchMedia("(prefers-reduced-motion: reduce)").matches;
}

function lerp(current, target, amount) {
  return current + (target - current) * amount;
}

export default function Photo({ src, alt, height, loading = "lazy" }) {
  const sceneRef = useRef(null);
  const photoRef = useRef(null);
  const shineRef = useRef(null);

  useEffect(() => {
    const scene = sceneRef.current;
    const photo = photoRef.current;
    if (!scene || !photo) return undefined;

    const current = { rx: 0, ry: 0, tz: 0, shine: 0, x: 50, y: 50, scale: 1 };
    const target = { rx: 0, ry: 0, tz: 0, shine: 0, x: 50, y: 50, scale: 1 };
    let raf = 0;
    let hovering = false;

    function paint() {
      photo.style.transform = `rotateX(${current.rx}deg) rotateY(${current.ry}deg) translateZ(${current.tz}px) scale(${current.scale})`;
      if (shineRef.current) {
        shineRef.current.style.opacity = String(current.shine);
        shineRef.current.style.background = `radial-gradient(circle at ${current.x}% ${current.y}%, rgba(255, 255, 255, 0.32), transparent 58%)`;
      }
    }

    function settled() {
      return (
        Math.abs(current.rx - target.rx) < STOP &&
        Math.abs(current.ry - target.ry) < STOP &&
        Math.abs(current.tz - target.tz) < STOP &&
        Math.abs(current.shine - target.shine) < 0.01 &&
        Math.abs(current.scale - target.scale) < 0.002
      );
    }

    function tick() {
      const amount = hovering ? FOLLOW : RETURN;
      current.rx = lerp(current.rx, target.rx, amount);
      current.ry = lerp(current.ry, target.ry, amount);
      current.tz = lerp(current.tz, target.tz, amount);
      current.shine = lerp(current.shine, target.shine, amount);
      current.x = lerp(current.x, target.x, amount);
      current.y = lerp(current.y, target.y, amount);
      current.scale = lerp(current.scale, target.scale, amount);
      paint();

      if (settled()) {
        current.rx = target.rx;
        current.ry = target.ry;
        current.tz = target.tz;
        current.shine = target.shine;
        current.scale = target.scale;
        paint();
        raf = 0;
        if (!hovering) {
          photo.classList.remove("is-tilting");
          photo.style.transform = "";
        }
        return;
      }

      raf = requestAnimationFrame(tick);
    }

    function start() {
      if (!raf) raf = requestAnimationFrame(tick);
    }

    function applyTilt(event) {
      if (!canTilt()) return;
      const rect = scene.getBoundingClientRect();
      if (!rect.width || !rect.height) return;
      const x = (event.clientX - rect.left) / rect.width;
      const y = (event.clientY - rect.top) / rect.height;

      hovering = true;
      photo.classList.add("is-tilting");
      target.ry = (x - 0.5) * MAX_TILT * 2;
      target.rx = (0.5 - y) * MAX_TILT * 2;
      target.tz = BACK_Z;
      target.scale = HOVER_SCALE;
      target.shine = 1;
      target.x = x * 100;
      target.y = y * 100;
      start();
    }

    function resetTilt() {
      hovering = false;
      target.rx = 0;
      target.ry = 0;
      target.tz = 0;
      target.scale = 1;
      target.shine = 0;
      start();
    }

    scene.addEventListener("pointerenter", applyTilt);
    scene.addEventListener("pointermove", applyTilt);
    scene.addEventListener("pointerleave", resetTilt);
    return () => {
      scene.removeEventListener("pointerenter", applyTilt);
      scene.removeEventListener("pointermove", applyTilt);
      scene.removeEventListener("pointerleave", resetTilt);
      if (raf) cancelAnimationFrame(raf);
      photo.classList.remove("is-tilting");
      photo.style.transform = "";
    };
  }, []);

  return (
    <div ref={sceneRef} className="photo-scene" style={{ height }}>
      <div ref={photoRef} className="photo">
        <img src={src} alt={alt} loading={loading} decoding="async" fetchPriority={loading === "eager" ? "high" : "auto"} />
        <div className="photo-shine" ref={shineRef} aria-hidden="true" />
      </div>
    </div>
  );
}
