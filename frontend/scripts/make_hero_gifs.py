from pathlib import Path

from PIL import Image

PHOTOS = Path(__file__).resolve().parents[1] / "public" / "assets" / "photos"
GIFS = Path(__file__).resolve().parents[1] / "public" / "assets" / "gifs"
TW, TH, FRAMES = 960, 540, 14

JOBS = [
    ("hero-cocker.png", "cocker.gif", 1.14, 0),
    ("dogs-playing.png", "dogs-playing.gif", 1.10, 36),
    ("cat-room.png", "cat-room.gif", 1.12, -24),
]


def cover(image):
    scale = max(TW / image.width, TH / image.height)
    image = image.resize((round(image.width * scale), round(image.height * scale)), Image.Resampling.LANCZOS)
    left = (image.width - TW) // 2
    top = (image.height - TH) // 2
    return image.crop((left, top, left + TW, top + TH))


def main():
    GIFS.mkdir(parents=True, exist_ok=True)
    for src_name, dest_name, zoom_end, pan in JOBS:
        base = cover(Image.open(PHOTOS / src_name).convert("RGB"))
        frames = []
        for index in range(FRAMES):
            t = index / (FRAMES - 1)
            zoom = 1 + (zoom_end - 1) * t
            crop_w, crop_h = max(2, int(TW / zoom)), max(2, int(TH / zoom))
            x = (TW - crop_w) // 2 + int(pan * t)
            y = (TH - crop_h) // 2
            x = max(0, min(x, TW - crop_w))
            y = max(0, min(y, TH - crop_h))
            frame = base.crop((x, y, x + crop_w, y + crop_h)).resize((TW, TH), Image.Resampling.LANCZOS)
            frames.append(frame)
        loop = frames + frames[-2:0:-1]
        paletted = [frame.convert("P", palette=Image.ADAPTIVE, colors=96) for frame in loop]
        dest = GIFS / dest_name
        paletted[0].save(dest, save_all=True, append_images=paletted[1:], duration=90, loop=0, optimize=True)
        print(f"{dest_name} {dest.stat().st_size}")


if __name__ == "__main__":
    main()
