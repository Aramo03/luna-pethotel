import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

function useTheme() {
  const [theme, setTheme] = useState(() => document.documentElement.dataset.theme || "light");

  useEffect(() => {
    const observer = new MutationObserver(() => {
      setTheme(document.documentElement.dataset.theme || "light");
    });
    observer.observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });
    return () => observer.disconnect();
  }, []);

  return theme;
}

export default function Button({ to, href, children, variant = "secondary", type = "button", onClick }) {
  const theme = useTheme();
  const dark = theme === "dark";
  const className = `btn ${variant === "primary" ? "btn-primary" : ""} ${variant === "light" ? "btn-light" : ""}`;
  const arrow =
    variant === "primary"
      ? dark
        ? "/assets/icons/arrow.svg"
        : "/assets/icons/arrow-dark.svg"
      : dark
        ? "/assets/icons/arrow-dark.svg"
        : "/assets/icons/arrow.svg";
  const content = (
    <>
      {children}
      <img src={arrow} width="16" height="16" alt="" />
    </>
  );

  if (to) {
    return (
      <Link className={className} to={to}>
        {content}
      </Link>
    );
  }

  if (href) {
    return (
      <a className={className} href={href} target="_blank" rel="noreferrer">
        {content}
      </a>
    );
  }

  return (
    <button className={className} type={type} onClick={onClick}>
      {content}
    </button>
  );
}
