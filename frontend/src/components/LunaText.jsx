export function splitLuna(text) {
  if (text == null || text === "") return text;
  return String(text)
    .split(/(Luna|&)/gi)
    .map((part, index) => {
      if (/^luna$/i.test(part)) {
        return (
          <span className="brand-luna" key={`${part}-${index}`}>
            {part}
          </span>
        );
      }
      if (part === "&") {
        return (
          <span className="amp" key={`${part}-${index}`}>
            &
          </span>
        );
      }
      return part;
    });
}

export default function LunaText({ text, as: Tag = "span", className, ...props }) {
  return (
    <Tag className={className} {...props}>
      {splitLuna(text)}
    </Tag>
  );
}
