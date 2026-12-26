import { paintLetter } from "../letterPaint.js";

export default function LetterPaint({ text, className = "", as: Tag = "p" }) {
  const parts = text.split(/(\s+)/);

  return (
    <Tag className={`letter-paint ${className}`.trim()} aria-label={text}>
      {parts.map((part, partIndex) =>
        /^\s+$/.test(part) ? (
          <span key={`space-${partIndex}`} aria-hidden="true">
            {part}
          </span>
        ) : (
          <span className="letter-word" key={`word-${partIndex}`} aria-hidden="true">
            {Array.from(part).map((char, index) => (
              <span
                className="letter"
                key={`${char}-${index}`}
                onMouseEnter={(event) => paintLetter(event.currentTarget)}
              >
                {char}
              </span>
            ))}
          </span>
        ),
      )}
    </Tag>
  );
}
