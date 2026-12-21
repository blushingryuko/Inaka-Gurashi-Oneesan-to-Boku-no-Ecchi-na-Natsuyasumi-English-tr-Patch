"""Local UI image patcher for Country Life (いなか暮らし v3.0.2).

Decrypts RPG Maker MZ .png_ UI assets from the user's own game folder,
cleanly renders English labels in matching warm brown rounded style,
and re-encrypts them back to .png_ using System.json's encryptionKey.
"""

import json
import os
from io import BytesIO
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BROWN_DARK = (58, 28, 16, 255)
BROWN_MID = (92, 48, 30, 255)
CREAM = (248, 236, 206, 255)
WHITE = (255, 255, 255, 255)

FONT_CANDIDATES = [
    r"C:\Windows\Fonts\ARLRDBD.TTF",   # Arial Rounded MT Bold
    r"C:\Windows\Fonts\seguibl.ttf",   # Segoe UI Black
    r"C:\Windows\Fonts\comicbd.ttf",   # Comic Sans Bold
    r"C:\Windows\Fonts\arialbd.ttf",   # Arial Bold
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]


def load_font(size: int) -> ImageFont.FreeTypeFont:
    for p in FONT_CANDIDATES:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def fit_font(draw: ImageDraw.ImageDraw, text: str, max_w: int, start_size: int, min_size: int = 10):
    for sz in range(start_size, min_size - 1, -1):
        font = load_font(sz)
        bbox = draw.multiline_textbbox((0, 0), text, font=font, align="center", stroke_width=max(2, sz // 8))
        if (bbox[2] - bbox[0]) <= max_w:
            return font
    return load_font(min_size)


def decrypt_png(path: Path, key: bytes):
    raw = path.read_bytes()
    header = raw[:16]
    buf = bytearray(raw[16:])
    for i in range(16):
        buf[i] ^= key[i]
    im = Image.open(BytesIO(bytes(buf))).convert("RGBA")
    return header, im


def encrypt_png(path: Path, header: bytes, im: Image.Image, key: bytes):
    out = BytesIO()
    im.save(out, format="PNG")
    data = bytearray(out.getvalue())
    for i in range(16):
        data[i] ^= key[i]
    path.write_bytes(header + bytes(data))


def draw_outlined_center(draw: ImageDraw.ImageDraw, cx: int, cy: int, text: str, font, fill, stroke_fill, stroke_w: int, spacing: int = 2):
    bbox = draw.multiline_textbbox((0, 0), text, font=font, align="center", spacing=spacing, stroke_width=stroke_w)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    x = cx - tw // 2 - bbox[0]
    y = cy - th // 2 - bbox[1]
    draw.multiline_text((x, y), text, font=font, fill=fill, align="center", spacing=spacing,
                        stroke_width=stroke_w, stroke_fill=stroke_fill)


def patch_bottom_button(im: Image.Image, label: str, max_size: int = 30) -> Image.Image:
    """Replace the bottom Japanese pill label on Menu-* / HUI-* / UI-stop icons."""
    w, h = im.size
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    canvas.alpha_composite(im)
    draw = ImageDraw.Draw(canvas)

    # Clear the lower label band softly using a rounded dark-brown pill that covers old JP text
    pill_h = max(34, int(h * 0.30))
    pill_y0 = h - pill_h - 1
    pill_y1 = h - 2

    font = fit_font(draw, label, w - 12, max_size, 14)
    sw = max(3, int(font.size * 0.14)) if hasattr(font, "size") else 3
    bbox = draw.textbbox((0, 0), label, font=font, stroke_width=sw)
    tw = bbox[2] - bbox[0]

    pill_w = min(w - 4, max(tw + 18, int(w * 0.72)))
    pill_x0 = (w - pill_w) // 2
    pill_x1 = pill_x0 + pill_w

    # Cover bottom Japanese text strip completely (keeps upper icon untouched)
    erase = ImageDraw.Draw(canvas)
    erase.rectangle([0, pill_y0 - 2, w, h], fill=(0, 0, 0, 0))
    # Re-composite only the upper region of the original image so circle border looks clean
    upper = im.crop((0, 0, w, pill_y0 + 6))
    canvas.alpha_composite(upper, (0, 0))

    draw.rounded_rectangle([pill_x0, pill_y0, pill_x1, pill_y1], radius=pill_h // 2,
                           fill=BROWN_DARK, outline=BROWN_MID, width=2)
    draw_outlined_center(draw, w // 2, (pill_y0 + pill_y1) // 2, label, font, WHITE, BROWN_DARK, sw)
    return canvas


def patch_ui_action(im: Image.Image) -> Image.Image:
    w, h = im.size
    out = im.copy()
    draw = ImageDraw.Draw(out)
    # Clean inner circle fill (matching the warm dark brown center)
    pad = int(w * 0.13)
    draw.ellipse([pad, pad, w - pad, h - pad], fill=(56, 26, 12, 255))
    text = "Solo\nAction"
    font = fit_font(draw, text, int(w * 0.62), 64, 24)
    draw_outlined_center(draw, w // 2, h // 2 - 4, text, font, WHITE, BROWN_DARK, 6, spacing=4)
    return out


def patch_danmen(im: Image.Image, label: str) -> Image.Image:
    w, h = im.size
    out = im.copy()
    draw = ImageDraw.Draw(out)
    # Fill inner button area cleanly
    draw.rounded_rectangle([12, 10, w - 12, h - 10], radius=12, fill=BROWN_DARK)
    font = fit_font(draw, label, w - 34, 34, 16)
    draw_outlined_center(draw, w // 2, h // 2, label, font, WHITE, BROWN_DARK, 2)
    return out


def patch_skill_today(im: Image.Image) -> Image.Image:
    w, h = im.size
    out = im.copy()
    draw = ImageDraw.Draw(out)
    # Replace the top centered header label ("今日の発情スキル回数")
    label = "Today's Arousal Skills"
    font = fit_font(draw, label, 380, 26, 14)
    # Clear old header band smoothly with transparent rounded pill
    draw.rectangle([260, 0, w - 260, 46], fill=(0, 0, 0, 0))
    draw.rounded_rectangle([268, 6, w - 268, 42], radius=14, fill=BROWN_DARK, outline=WHITE, width=2)
    draw_outlined_center(draw, w // 2, 24, label, font, WHITE, BROWN_DARK, 2)
    return out


def patch_name_banner(im: Image.Image, label: str, fill_rgb: tuple) -> Image.Image:
    w, h = im.size
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(out)
    # Draw crisp slanted dark brown banner with white border (matches original style)
    pts = [(0, int(h * 0.20)), (int(w * 0.86), int(h * 0.14)), (int(w * 0.96), int(h * 0.86)), (0, int(h * 0.90))]
    draw.polygon(pts, fill=BROWN_DARK, outline=WHITE)
    draw.line(pts + [pts[0]], fill=WHITE, width=5)
    font = fit_font(draw, label, int(w * 0.72), int(h * 0.60), 24)
    draw_outlined_center(draw, int(w * 0.44), int(h * 0.50), label, font, fill_rgb, WHITE, 8)
    # Extra outer brown outline simulation by drawing thin layer behind
    layered = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layered)
    ld.polygon(pts, fill=BROWN_DARK, outline=WHITE)
    ld.line(pts + [pts[0]], fill=WHITE, width=5)
    draw_outlined_center(ld, int(w * 0.44), int(h * 0.50), label, font, WHITE, BROWN_DARK, 14)
    draw_outlined_center(ld, int(w * 0.44), int(h * 0.50), label, font, fill_rgb, WHITE, 6)
    return layered


def patch_intro_banner(im: Image.Image, label: str) -> Image.Image:
    w, h = im.size
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(out)
    pts = [(0, int(h * 0.12)), (int(w * 0.93), int(h * 0.12)), (int(w * 0.98), int(h * 0.88)), (0, int(h * 0.88))]
    draw.polygon(pts, fill=(145, 92, 68, 255), outline=WHITE)
    draw.line(pts + [pts[0]], fill=WHITE, width=4)
    font = fit_font(draw, label, int(w * 0.82), int(h * 0.54), 16)
    draw_outlined_center(draw, int(w * 0.48), int(h * 0.50), label, font, WHITE, (90, 48, 30, 255), 3)
    return out


def patch_tokusei_card(im: Image.Image, title: str, desc: str, title_color: tuple, band_color: tuple) -> Image.Image:
    w, h = im.size
    out = im.copy()
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    # Cover the original Japanese text band cleanly with a translucent styled card plate
    y0, y1 = int(h * 0.34), int(h * 0.72)
    od.rounded_rectangle([14, y0, w - 14, y1], radius=22, fill=band_color, outline=WHITE, width=4)
    out.alpha_composite(overlay)

    draw = ImageDraw.Draw(out)
    t_font = fit_font(draw, title, w - 56, 54, 24)
    draw_outlined_center(draw, w // 2, y0 + 58, title, t_font, title_color, WHITE, 6)

    d_font = fit_font(draw, desc, w - 64, 28, 16)
    draw_outlined_center(draw, w // 2, (y0 + 112 + y1) // 2, desc, d_font, WHITE, BROWN_DARK, 3, spacing=6)
    return out


def patch_title_logo(im: Image.Image) -> Image.Image:
    w, h = im.size
    out = im.copy()
    draw = ImageDraw.Draw(out)
    # Subtle English subtitle ribbon right below the Japanese title plaque
    label = "COUNTRY LIFE"
    font = fit_font(draw, label, 360, 34, 18)
    cx = int(w * 0.48)
    cy = int(h * 0.53)
    draw.rounded_rectangle([cx - 175, cy - 26, cx + 175, cy + 26], radius=20,
                           fill=(242, 218, 160, 245), outline=BROWN_MID, width=4)
    draw_outlined_center(draw, cx, cy, label, font, (196, 98, 28, 255), BROWN_DARK, 3)
    return out


def patch_map_area_icon(im: Image.Image, label: str) -> Image.Image:
    """Replace the bottom Japanese label on MAP-img-*.png_ diamond area icons."""
    w, h = im.size
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    pill_h = 36
    pill_y0 = h - pill_h - 4
    pill_y1 = h - 4
    # Keep upper diamond art completely untouched
    canvas.alpha_composite(im.crop((0, 0, w, pill_y0 + 10)), (0, 0))
    draw = ImageDraw.Draw(canvas)
    font = fit_font(draw, label, w - 22, 26, 14)
    sw = max(2, int(font.size * 0.12)) if hasattr(font, "size") else 2
    bbox = draw.textbbox((0, 0), label, font=font, stroke_width=sw)
    pill_w = min(w - 6, max((bbox[2] - bbox[0]) + 24, 96))
    px0 = (w - pill_w) // 2
    draw.rounded_rectangle([px0, pill_y0, px0 + pill_w, pill_y1], radius=pill_h // 2,
                           fill=BROWN_DARK, outline=(196, 128, 88, 255), width=2)
    draw_outlined_center(draw, w // 2, (pill_y0 + pill_y1) // 2, label, font, WHITE, BROWN_DARK, sw)
    return canvas


def patch_shrine_button(im: Image.Image, label: str, fill_rgb: tuple) -> Image.Image:
    """Replace kanji inside shrine circular worship buttons (Clap / Pray / Bow)."""
    w, h = im.size
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(out)
    draw.ellipse([4, 4, w - 4, h - 4], fill=BROWN_DARK, outline=WHITE, width=7)
    font = fit_font(draw, label, int(w * 0.72), 62, 24)
    draw_outlined_center(draw, w // 2, h // 2 - 2, label, font, WHITE, BROWN_DARK, 10)
    draw_outlined_center(draw, w // 2, h // 2 - 2, label, font, fill_rgb, WHITE, 5)
    return out


def patch_shrine_text_img(im: Image.Image, label: str, fill_rgb: tuple, outline_rgb: tuple, max_sz: int = 120) -> Image.Image:
    """Replace standalone transparent Japanese text banners (Success / Fail / Time Up / Title)."""
    w, h = im.size
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(out)
    font = fit_font(draw, label, w - 16, max_sz, 16)
    sw_out = max(4, int(font.size * 0.16)) if hasattr(font, "size") else 5
    sw_in = max(2, int(font.size * 0.08)) if hasattr(font, "size") else 2
    draw_outlined_center(draw, w // 2, h // 2, label, font, WHITE, outline_rgb, sw_out)
    draw_outlined_center(draw, w // 2, h // 2, label, font, fill_rgb, WHITE, sw_in)
    return out


def patch_time_bubble(im: Image.Image, label: str) -> Image.Image:
    """Replace text inside white oval time-of-day speech bubbles (Morning!, Noon~♡, etc.)."""
    w, h = im.size
    out = im.copy()
    draw = ImageDraw.Draw(out)
    # Paint cleanly over inner white region (preserves bubble outline + tail)
    draw.ellipse([int(w * 0.04), int(h * 0.14), int(w * 0.96), int(h * 0.78)], fill=WHITE)
    font = fit_font(draw, label, int(w * 0.72), 68, 22)
    draw_outlined_center(draw, w // 2, int(h * 0.46), label, font, (24, 20, 18, 255), WHITE, 1)
    return out


MAP_AREA_MAP = {
    "MAP-img-bath.png_": "Bath",
    "MAP-img-bus.png_": "Bus Stop",
    "MAP-img-dagashi.png_": "Candy Shop",
    "MAP-img-garden.png_": "Yard",
    "MAP-img-hatake.png_": "Farm",
    "MAP-img-ima.png_": "Living Rm",
    "MAP-img-kitchen.png_": "Kitchen",
    "MAP-img-river.png_": "River",
    "MAP-img-shukai.png_": "Hall",
    "MAP-img-toilet.png_": "Toilet",
    "MAP-img-tree.png_": "Mountain",
}

SHRINE_BTN_MAP = {
    "shrine-btn-hakushu.png_": ("Clap", (126, 198, 72, 255)),
    "shrine-btn-prey.png_": ("Pray", (255, 118, 36, 255)),
    "shrine-btn-rei.png_": ("Bow", (48, 168, 255, 255)),
}

SHRINE_TEXT_MAP = {
    "shrine-fault.png_": ("Fail!", (28, 28, 28, 255), (28, 28, 28, 255), 160),
    "shrine-out.png_": ("Time Up!", (236, 56, 56, 255), WHITE, 32),
    "shrine-success.png_": ("Success!", (248, 126, 178, 255), (140, 52, 92, 255), 160),
    "shrine-title.png_": ("Follow the right steps to pray!", (246, 142, 74, 255), BROWN_DARK, 46),
}

TIME_BUBBLE_MAP = {
    "time-1-asa.png_": "Morning!",
    "time-2-hiru.png_": "Noon~!",
    "time-3-gogo.png_": "Afternoon!",
    "time-4-yu.png_": "Evening!",
    "time-5-yoi.png_": "Early Night~",
    "time-6-yoru.png_": "Night~",
}


BUTTON_MAP = {
    "Menu-faq.png_": "Guide",
    "Menu-item.png_": "Items",
    "Menu-load.png_": "Load",
    "Menu-quest.png_": "Quest",
    "Menu-record.png_": "Memories",
    "Menu-save.png_": "Save",
    "Menu-skill.png_": "Skills",
    "Menu-skip.png_": "Skip",
    "Menu-status.png_": "Status",
    "Menu-zukan.png_": "Index",
    "HUI-change.png_": "Swap",
    "HUI-fin-off.png_": "Cum",
    "HUI-fin-on.png_": "Cum",
    "HUI-speed1-off.png_": "Slow",
    "HUI-speed1-on.png_": "Slow",
    "HUI-speed2-off.png_": "Fast",
    "HUI-speed2-on.png_": "Fast",
    "HUI-speed3-off.png_": "Max",
    "HUI-speed3-on.png_": "Max",
    "HUI-stop.png_": "Stop",
    "UI-stop.png_": "Stop",
}

NAME_MAP = {
    "name-dagashi.png_": ("Yuko", (255, 168, 186, 255)),
    "name-farmer.png_": ("Azusa", (255, 108, 36, 255)),
    "name-haha.png_": ("Misaki", (142, 198, 108, 255)),
    "name-mika.png_": ("Mika", (214, 156, 255, 255)),
    "name-musume.png_": ("Natsuki", (255, 196, 24, 255)),
    "name-yan.png_": ("Erika", (48, 164, 255, 255)),
}

INTRO_MAP = {
    "intro-dagashi.png_": "Risky Lingerie",
    "intro-farmer.png_": "No Bra!!",
    "intro-haha.png_": "Sexless!",
    "intro-mika.png_": "Experienced",
    "intro-musume.png_": "Likes It Raw!",
    "intro-yan.png_": "Pushover!",
}

TOKUSEI_MAP = {
    "tokusei-luck.png_": ("Lucky", "Born with great luck.\nHigher rare gacha\nodds!", (255, 118, 24, 255), (218, 72, 68, 252)),
    "tokusei-money.png_": ("Rich Kid", "Mom gave you extra\npocket money!\nStart with ¥10,000!", (255, 186, 36, 255), (176, 128, 38, 252)),
    "tokusei-night.png_": ("Night Owl", "Born for the night!\nStaying up late costs\nno extra stamina!", (96, 188, 255, 255), (20, 34, 62, 252)),
    "tokusei-study.png_": ("Studious", "Study hard to unlock\nspecial skills!\nSkill Points +2", (134, 224, 88, 255), (68, 118, 42, 252)),
    "tokusei-zeturin.png_": ("Stamina King", "Natural lewd skill!\nMakes it easier to\nmake girls climax!", (255, 132, 210, 255), (216, 124, 146, 252)),
}


def patch_all_ui_images(game_dir: Path, preview_dir: Path = None) -> int:
    sys_data = json.loads((game_dir / "data" / "System.json").read_text(encoding="utf-8"))
    if not sys_data.get("hasEncryptedImages"):
        raise RuntimeError("Expected encrypted RPG Maker MZ images (.png_)")
    key = bytes.fromhex(sys_data["encryptionKey"])
    pic_dir = game_dir / "img" / "pictures"
    count = 0

    def apply(rel_path: Path, fn):
        nonlocal count
        if not rel_path.exists():
            return
        header, im = decrypt_png(rel_path, key)
        patched = fn(im)
        encrypt_png(rel_path, header, patched, key)
        if preview_dir:
            preview_dir.mkdir(parents=True, exist_ok=True)
            patched.save(preview_dir / rel_path.name.replace(".png_", ".png"))
        count += 1

    for fname, label in BUTTON_MAP.items():
        apply(pic_dir / fname, lambda im, l=label: patch_bottom_button(im, l))

    apply(pic_dir / "UI-action.png_", patch_ui_action)
    apply(pic_dir / "danmen-off.png_", lambda im: patch_danmen(im, "X-Ray OFF"))
    apply(pic_dir / "danmen-on.png_", lambda im: patch_danmen(im, "X-Ray ON"))
    apply(pic_dir / "skill-today.png_", patch_skill_today)

    for fname, (label, color) in NAME_MAP.items():
        apply(pic_dir / "name" / fname, lambda im, l=label, c=color: patch_name_banner(im, l, c))

    for fname, label in INTRO_MAP.items():
        apply(pic_dir / "name" / fname, lambda im, l=label: patch_intro_banner(im, l))

    for fname, (title, desc, tc, bc) in TOKUSEI_MAP.items():
        apply(pic_dir / fname, lambda im, t=title, d=desc, tc=tc, bc=bc: patch_tokusei_card(im, t, d, tc, bc))

    for fname, label in MAP_AREA_MAP.items():
        apply(pic_dir / fname, lambda im, l=label: patch_map_area_icon(im, l))

    for fname, (label, color) in SHRINE_BTN_MAP.items():
        apply(pic_dir / "ss" / "game" / fname, lambda im, l=label, c=color: patch_shrine_button(im, l, c))

    for fname, (label, fill_c, out_c, msz) in SHRINE_TEXT_MAP.items():
        apply(pic_dir / "ss" / "game" / fname, lambda im, l=label, f=fill_c, o=out_c, m=msz: patch_shrine_text_img(im, l, f, o, m))

    for fname, label in TIME_BUBBLE_MAP.items():
        apply(pic_dir / "ss" / "sd" / fname, lambda im, l=label: patch_time_bubble(im, l))

    apply(game_dir / "img" / "titles2" / "いなか暮らし.png_", patch_title_logo)
    return count


if __name__ == "__main__":
    import sys
    gd = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    n = patch_all_ui_images(gd)
    print(f"Patched {n} UI images successfully.")
