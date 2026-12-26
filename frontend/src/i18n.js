import en from "./i18n/en.js";
import ru from "./i18n/ru.js";
import hy from "./i18n/hy.js";

export const languages = [
  { code: "en", label: "EN", flag: "gb" },
  { code: "ru", label: "RU", flag: "ru" },
  { code: "hy", label: "HY", flag: "am" },
];

export const copy = { en, ru, hy };

export function localizeRoom(room, t) {
  if (!room) return room;
  const translated = t.rooms?.[room.slug];
  return translated ? { ...room, ...translated } : room;
}

export function localizeReview(review, t) {
  if (!review) return review;
  const translated = t.reviewItems?.[review.owner_name];
  return translated ? { ...review, ...translated } : review;
}

export function localizeFaq(faq, index, t) {
  const translated = t.faqItems?.[index];
  if (!translated) return faq;
  return { ...faq, question: translated[0], answer: translated[1] };
}
