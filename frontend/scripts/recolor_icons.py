from pathlib import Path

ICONS = Path(__file__).resolve().parents[1] / "public" / "assets" / "icons"
PALETTE = {
    "#6f1d1b",
    "#bb9457",
    "#432818",
    "#99582a",
    "#ffe6a7",
}
MAP = {
    "#405641": "#6f1d1b",
    "#855122": "#99582a",
    "#4a2f24": "#432818",
    "#4A2F24": "#432818",
    "#755c4d": "#99582a",
    "#755C4D": "#99582a",
    "#c58a4a": "#bb9457",
    "#C58A4A": "#bb9457",
    "#e8b66a": "#bb9457",
    "#E8B66A": "#bb9457",
    "#fffcf7": "#ffe6a7",
    "#FFFCF7": "#ffe6a7",
    "#fff8ec": "#ffe6a7",
    "#FFF8EC": "#ffe6a7",
    "#ffffff": "#ffe6a7",
    "#FFFFFF": "#ffe6a7",
    "#fff": "#ffe6a7",
    "#FFF": "#ffe6a7",
    "white": "#ffe6a7",
    "#d6e2ce": "#bb9457",
    "#D6E2CE": "#bb9457",
    "#e8d099": "#bb9457",
    "#E8D099": "#bb9457",
    "#ede9dd": "#ffe6a7",
    "#EDE9DD": "#ffe6a7",
}


def nearest(hex_color):
    value = hex_color.lstrip("#")
    if len(value) == 3:
        value = "".join(ch * 2 for ch in value)
    rgb = tuple(int(value[i : i + 2], 16) for i in (0, 2, 4))
    choices = []
    for item in PALETTE:
        other = tuple(int(item[i : i + 2], 16) for i in (1, 3, 5))
        dist = sum((a - b) ** 2 for a, b in zip(rgb, other))
        choices.append((dist, item))
    return min(choices)[1]


def recolor(text):
    for old, new in MAP.items():
        text = text.replace(old, new)
    import re

    def replace(match):
        color = match.group(0)
        lowered = color.lower()
        if lowered in PALETTE:
            return lowered
        return nearest(color)

    return re.sub(r"#[0-9A-Fa-f]{3,8}", replace, text)


def main():
    for path in sorted(ICONS.glob("*.svg")):
        original = path.read_text(encoding="utf-8")
        updated = recolor(original)
        if updated != original:
            path.write_text(updated, encoding="utf-8")
            print(path.name)


if __name__ == "__main__":
    main()
