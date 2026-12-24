#!/usr/bin/env python3
"""Generate Android launcher, round, and adaptive icons from assets/logo.jpg."""
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "logo.jpg"
RES = ROOT / "app" / "src" / "main" / "res"
COLORS_XML = RES / "values" / "colors.xml"
IN_APP_LOGO = ROOT / "app" / "src" / "main" / "assets" / "logo.jpg"

DENSITIES = {
    "mdpi": (48, 108),
    "hdpi": (72, 162),
    "xhdpi": (96, 216),
    "xxhdpi": (144, 324),
    "xxxhdpi": (192, 432),
}


def sample_edge_color(img: Image.Image) -> tuple[int, int, int]:
    w, h = img.size
    pts = [(4, 4), (w - 5, 4), (4, h - 5), (w - 5, h - 5)]
    cols = [img.getpixel(p)[:3] for p in pts]
    return tuple(sum(c[i] for c in cols) // 4 for i in range(3))


def center_crop_square(img: Image.Image, zoom: float = 1.0) -> Image.Image:
    w, h = img.size
    side = int(min(w, h) / zoom)
    left = (w - side) // 2
    top = (h - side) // 2
    return img.crop((left, top, left + side, top + side))


def make_rounded(img: Image.Image, size: int, radius_frac: float) -> Image.Image:
    ss = 4
    big = size * ss
    resized = img.resize((big, big), Image.Resampling.LANCZOS).convert("RGBA")
    mask = Image.new("L", (big, big), 0)
    draw = ImageDraw.Draw(mask)
    r = int(big * radius_frac)
    draw.rounded_rectangle((0, 0, big - 1, big - 1), radius=r, fill=255)
    resized.putalpha(mask)
    return resized.resize((size, size), Image.Resampling.LANCZOS)


def make_circle(img: Image.Image, size: int) -> Image.Image:
    ss = 4
    big = size * ss
    resized = img.resize((big, big), Image.Resampling.LANCZOS).convert("RGBA")
    mask = Image.new("L", (big, big), 0)
    draw = ImageDraw.Draw(mask)
    draw.ellipse((0, 0, big - 1, big - 1), fill=255)
    resized.putalpha(mask)
    return resized.resize((size, size), Image.Resampling.LANCZOS)


def make_adaptive_foreground(img: Image.Image, size: int, bg: tuple[int, int, int]) -> Image.Image:
    # Fill with the exact sampled background so any launcher crop is seamless.
    canvas = Image.new("RGBA", (size, size), (*bg, 255))
    inner = int(size * 0.90)
    art = img.resize((inner, inner), Image.Resampling.LANCZOS).convert("RGBA")
    # Gently feather outer 10% so the dark glow melts seamlessly into bg.
    mask = Image.new("L", (inner, inner), 255)
    px = mask.load()
    fade = max(1, int(inner * 0.10))
    for y in range(inner):
        dy = min(y, inner - 1 - y)
        for x in range(inner):
            dx = min(x, inner - 1 - x)
            d = min(dx, dy)
            if d < fade:
                px[x, y] = int(255 * (d / fade))
    offset = (size - inner) // 2
    canvas.paste(art, (offset, offset), mask)
    return canvas


def main() -> None:
    if not SRC.exists():
        raise FileNotFoundError(f"Logo source not found: {SRC}")

    src = Image.open(SRC).convert("RGB")
    bg = sample_edge_color(src)
    bg_hex = f"#{bg[0]:02X}{bg[1]:02X}{bg[2]:02X}"
    print(f"Loaded {SRC} ({src.size[0]}x{src.size[1]}), sampled edge color {bg_hex}")

    # Update ic_launcher_background to match logo corners seamlessly
    if COLORS_XML.exists():
        text = COLORS_XML.read_text(encoding="utf-8")
        import re
        updated = re.sub(
            r'(<color name="ic_launcher_background">)[^<]+(</color>)',
            rf"\1{bg_hex}\2",
            text,
        )
        COLORS_XML.write_text(updated, encoding="utf-8")

    # Slightly zoom legacy icons so the snake fills launcher badges boldly
    square = center_crop_square(src, zoom=1.18)
    adaptive_src = center_crop_square(src, zoom=1.0)

    for density, (legacy_px, fg_px) in DENSITIES.items():
        out_dir = RES / f"mipmap-{density}"
        out_dir.mkdir(parents=True, exist_ok=True)
        make_rounded(square, legacy_px, 0.20).save(out_dir / "ic_launcher.png", "PNG")
        make_circle(square, legacy_px).save(out_dir / "ic_launcher_round.png", "PNG")
        make_adaptive_foreground(adaptive_src, fg_px, bg).save(
            out_dir / "ic_launcher_foreground.png", "PNG"
        )
        print(f"  mipmap-{density}: {legacy_px}px / {fg_px}px fg")

    # Write a lightweight 320x320 logo copy for the in-game start screen
    IN_APP_LOGO.parent.mkdir(parents=True, exist_ok=True)
    square.resize((320, 320), Image.Resampling.LANCZOS).save(
        IN_APP_LOGO, "JPEG", quality=86, optimize=True
    )
    print(f"Updated in-app logo: {IN_APP_LOGO}")


if __name__ == "__main__":
    main()
