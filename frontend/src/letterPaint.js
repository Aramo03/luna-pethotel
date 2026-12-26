const HOVER_COLORS = [
  "#FFB685",
  "#FFCEAE",
  "#FF9D5C",
  "#FFE7D6",
  "#FFB685",
  "#FF9D5C",
  "#FFCEAE",
  "#FFE7D6",
];

let colorIndex = 0;
const timers = new WeakMap();

export function paintLetter(letter) {
  if (!letter || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

  const prev = timers.get(letter);
  if (prev) clearTimeout(prev);

  letter.classList.add("is-hot", "is-wobble");
  letter.style.color = HOVER_COLORS[colorIndex];
  colorIndex = (colorIndex + 1) % HOVER_COLORS.length;

  const hold = window.setTimeout(() => {
    letter.classList.remove("is-hot", "is-wobble");
    letter.style.color = "";
  }, 1000);

  timers.set(letter, hold);
}
