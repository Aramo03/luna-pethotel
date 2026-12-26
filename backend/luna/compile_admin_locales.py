import struct
from pathlib import Path

from luna.admin_translations import HY, RU

BASE_DIR = Path(__file__).resolve().parent.parent
CATALOGS = {
    "ru": (RU, "nplurals=3; plural=(n%10==1 && n%100!=11 ? 0 : n%10>=2 && n%10<=4 && (n%100<10 || n%100>=20) ? 1 : 2);"),
    "hy": (HY, "nplurals=2; plural=(n > 1);"),
}


def po_escape(value):
    return value.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


def write_po(path, messages, plural):
    lines = [
        'msgid ""',
        'msgstr ""',
        '"Content-Type: text/plain; charset=UTF-8\\n"',
        f'"Plural-Forms: {plural}\\n"',
        "",
    ]
    for msgid, msgstr in sorted(messages.items()):
        lines.append(f'msgid "{po_escape(msgid)}"')
        lines.append(f'msgstr "{po_escape(msgstr)}"')
        lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


def write_mo(path, messages, plural):
    catalog = {"": f"Content-Type: text/plain; charset=UTF-8\nPlural-Forms: {plural}\n"}
    catalog.update(messages)
    keys = sorted(catalog)
    ids = b""
    strs = b""
    offsets = []
    for key in keys:
        id_bytes = key.encode("utf-8")
        str_bytes = catalog[key].encode("utf-8")
        offsets.append((len(ids), len(id_bytes), len(strs), len(str_bytes)))
        ids += id_bytes + b"\0"
        strs += str_bytes + b"\0"
    keystart = 7 * 4 + 16 * len(keys)
    valuestart = keystart + len(ids)
    koffsets = []
    voffsets = []
    for id_offset, id_len, str_offset, str_len in offsets:
        koffsets += [id_len, id_offset + keystart]
        voffsets += [str_len, str_offset + valuestart]
    output = struct.pack("Iiiiiii", 0x950412DE, 0, len(keys), 7 * 4, 7 * 4 + len(keys) * 8, 0, 0)
    output += struct.pack("<" + "i" * len(koffsets), *koffsets)
    output += struct.pack("<" + "i" * len(voffsets), *voffsets)
    output += ids + strs
    path.write_bytes(output)


def main():
    for lang, (messages, plural) in CATALOGS.items():
        folder = BASE_DIR / "locale" / lang / "LC_MESSAGES"
        folder.mkdir(parents=True, exist_ok=True)
        write_po(folder / "django.po", messages, plural)
        write_mo(folder / "django.mo", messages, plural)
        print(f"compiled {lang}: {len(messages)} strings")


if __name__ == "__main__":
    main()
