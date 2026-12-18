from collections.abc import Mapping
from dataclasses import dataclass
from functools import lru_cache
from io import BytesIO
import logging
from pathlib import Path
import re
from typing import Any
from urllib.parse import urlparse

import httpx
from PIL import Image, ImageDraw, ImageFont, ImageOps, UnidentifiedImageError

from app.config import settings

logger = logging.getLogger(__name__)

WIDTH = 1200
HEIGHT = 630

INK_COLOR = "#0B1536"
MUTED_COLOR = "#33457A"
PAPER_COLOR = "#F3F6FF"
PAPER_SOFT_COLOR = "#E6EEFF"
LIME_COLOR = "#32E05B"
COBALT_COLOR = "#1646CE"
COBALT_DEEP_COLOR = "#0F34A3"
WHITE_COLOR = "#FFFFFF"

CARD_BOX = (42, 38, 1140, 578)
CARD_RADIUS = 28
SPINE_X = 1088

_RE_FENCED_CODE = re.compile(r"```[^\n]*\n?([\s\S]*?)```")
_RE_INLINE_CODE = re.compile(r"`([^`]+)`")
_RE_IMAGE = re.compile(r"!\[([^\]]*)\]\([^)]*\)")
_RE_LINK = re.compile(r"\[([^\]]+)\]\([^)]*\)")
_RE_REF_LINK = re.compile(r"\[([^\]]+)\]\[[^\]]*\]")
_RE_BLOCKQUOTE = re.compile(r"(?m)^\s{0,3}(?:>\s*)+")
_RE_HEADING = re.compile(r"(?m)^\s{0,3}#{1,6}\s+")
_RE_HR = re.compile(r"(?m)^\s{0,3}(?:[-*_]\s*){3,}$")
_RE_UL = re.compile(r"(?m)^\s{0,3}[-*+]\s+")
_RE_OL = re.compile(r"(?m)^\s{0,3}\d+[.)]\s+")
_RE_ESCAPE = re.compile(r"\\([\\`*_{}\[\]()#+\-.!~>])")
_RE_STRIKE = re.compile(r"~~(.+?)~~")
_RE_MULTI_STAR = re.compile(r"\*{2,}(.+?)\*{2,}")
_RE_SINGLE_STAR = re.compile(r"\*([^\s*](?:[^*]*?[^\s*])?)\*")
_RE_MULTI_UNDER = re.compile(r"_{2,}(.+?)_{2,}")
_RE_SINGLE_UNDER = re.compile(r"(?<!\w)_(.+?)_(?!\w)")
_RE_STRAY_STARS = re.compile(r"\*{2,}")
_RE_STRAY_UNDERS = re.compile(r"_{2,}")
_RE_EDGE_STAR = re.compile(r"(?<!\S)\*(?=\S)|(?<=\S)\*(?!\S)")
_RE_EDGE_UNDER = re.compile(r"(?<!\S)_(?=\S)|(?<=\S)_(?!\S)")


@dataclass(frozen=True, slots=True)
class TierPalette:
    accent: str
    soft: str
    badge_ink: str


TIER_PALETTES: dict[str, TierPalette] = {
    "diamond": TierPalette("#38BDF8", "#E0F2FE", INK_COLOR),
    "platinum": TierPalette("#CBD5E1", "#F1F5F9", INK_COLOR),
    "gold": TierPalette("#FACC15", "#FEF9C3", INK_COLOR),
    "silver": TierPalette("#94A3B8", "#F1F5F9", INK_COLOR),
    "bronze": TierPalette("#FB923C", "#FFEDD5", INK_COLOR),
    "dirt": TierPalette("#D97706", "#FEF3C7", INK_COLOR),
    "unrated": TierPalette("#E2E8F0", "#F8FAFC", INK_COLOR),
    "default": TierPalette(LIME_COLOR, "#DCFCE7", INK_COLOR),
}

_BUNDLED_FONTS_DIR = Path(__file__).resolve().parent.parent / "assets" / "fonts"

_BUNDLED_FONT_FILES: dict[str, str] = {
    "display": "Unbounded-Bold.ttf",
    "bold": "Manrope-Bold.ttf",
    "regular": "Manrope-Medium.ttf",
    "body": "Manrope-Medium.ttf",
    "mono": "JetBrainsMono-Bold.ttf",
}

_FONT_CANDIDATES: dict[str, list[tuple[str, str | None]]] = {
    "display": [
        ("C:/Windows/Fonts/bahnschrift.ttf", "Bold"),
        ("C:/Windows/Fonts/segoeuib.ttf", None),
        ("C:/Windows/Fonts/arialbd.ttf", None),
        ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", None),
        ("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", None),
        ("/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf", None),
    ],
    "bold": [
        ("C:/Windows/Fonts/segoeuib.ttf", None),
        ("C:/Windows/Fonts/arialbd.ttf", None),
        ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", None),
        ("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", None),
        ("/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf", None),
    ],
    "regular": [
        ("C:/Windows/Fonts/seguisb.ttf", None),
        ("C:/Windows/Fonts/segoeui.ttf", None),
        ("C:/Windows/Fonts/bahnschrift.ttf", "SemiBold"),
        ("C:/Windows/Fonts/arial.ttf", None),
        ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", None),
        ("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf", None),
        ("/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf", None),
    ],
    "body": [
        ("C:/Windows/Fonts/seguisb.ttf", None),
        ("C:/Windows/Fonts/segoeui.ttf", None),
        ("C:/Windows/Fonts/bahnschrift.ttf", "SemiBold"),
        ("C:/Windows/Fonts/arial.ttf", None),
        ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", None),
        ("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf", None),
        ("/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf", None),
    ],
    "mono": [
        ("C:/Windows/Fonts/consolab.ttf", None),
        ("C:/Windows/Fonts/bahnschrift.ttf", "SemiBold Condensed"),
        ("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", None),
        ("/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf", None),
        ("/usr/share/fonts/truetype/noto/NotoSansMono-Bold.ttf", None),
        ("C:/Windows/Fonts/arialbd.ttf", None),
    ],
}


def strip_markdown(text: str | None) -> str:
    """Remove Markdown formatting and collapse line breaks into clean single spaces."""
    if not text:
        return ""

    cleaned = text.replace("\r\n", "\n").replace("\r", "\n")
    cleaned = _RE_FENCED_CODE.sub(r"\1", cleaned)
    cleaned = _RE_INLINE_CODE.sub(r"\1", cleaned)
    cleaned = _RE_IMAGE.sub(r"\1", cleaned)
    cleaned = _RE_LINK.sub(r"\1", cleaned)
    cleaned = _RE_REF_LINK.sub(r"\1", cleaned)

    # Strip blockquotes before headings so nested `> # Title` is cleaned cleanly.
    cleaned = _RE_BLOCKQUOTE.sub("", cleaned)
    cleaned = _RE_HEADING.sub("", cleaned)
    cleaned = _RE_HR.sub("", cleaned)
    cleaned = _RE_UL.sub("", cleaned)
    cleaned = _RE_OL.sub("", cleaned)
    cleaned = _RE_ESCAPE.sub(r"\1", cleaned)

    for _ in range(4):
        prev = cleaned
        cleaned = _RE_STRIKE.sub(r"\1", cleaned)
        cleaned = _RE_MULTI_STAR.sub(r"\1", cleaned)
        cleaned = _RE_SINGLE_STAR.sub(r"\1", cleaned)
        cleaned = _RE_MULTI_UNDER.sub(r"\1", cleaned)
        cleaned = _RE_SINGLE_UNDER.sub(r"\1", cleaned)
        if cleaned == prev:
            break

    cleaned = cleaned.replace("`", "")
    cleaned = cleaned.replace("~~", "")
    cleaned = _RE_STRAY_STARS.sub("", cleaned)
    cleaned = _RE_STRAY_UNDERS.sub("", cleaned)
    cleaned = _RE_EDGE_STAR.sub("", cleaned)
    cleaned = _RE_EDGE_UNDER.sub("", cleaned)

    return " ".join(cleaned.split())


def _get_palette(rank_or_theme: str | None) -> tuple[str, TierPalette]:
    key = (rank_or_theme or "").strip().lower()
    if key == "unrated":
        return ("Без оценок".upper(), TIER_PALETTES["unrated"])
    if key in ("", "lime", "default"):
        return ("KOCKERS", TIER_PALETTES["default"])
    palette = TIER_PALETTES.get(key)
    if palette is None:
        return ("KOCKERS", TIER_PALETTES["default"])
    return (key.upper(), palette)


def _hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    cleaned = hex_color.lstrip("#")
    return (int(cleaned[0:2], 16), int(cleaned[2:4], 16), int(cleaned[4:6], 16))


def _hex_to_rgba(hex_color: str, alpha: int = 255) -> tuple[int, int, int, int]:
    r, g, b = _hex_to_rgb(hex_color)
    return (r, g, b, alpha)


def _blend_rgb(c1: str, c2: str, t: float) -> tuple[int, int, int]:
    r1, g1, b1 = _hex_to_rgb(c1)
    r2, g2, b2 = _hex_to_rgb(c2)
    return (
        round(r1 + (r2 - r1) * t),
        round(g1 + (g2 - g1) * t),
        round(b1 + (b2 - b1) * t),
    )


@lru_cache(maxsize=96)
def _load_font(
    size: int, kind: str = "display"
) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    bundled_name = _BUNDLED_FONT_FILES.get(kind, _BUNDLED_FONT_FILES["display"])
    bundled_path = _BUNDLED_FONTS_DIR / bundled_name
    if bundled_path.is_file():
        try:
            return ImageFont.truetype(str(bundled_path), size=size)
        except OSError:
            pass

    candidates = _FONT_CANDIDATES.get(kind, _FONT_CANDIDATES["display"])
    for path, variation in candidates:
        if Path(path).is_file():
            try:
                font = ImageFont.truetype(path, size=size)
                if variation and hasattr(font, "set_variation_by_name"):
                    try:
                        font.set_variation_by_name(variation)
                    except (OSError, ValueError):
                        pass
                return font
            except OSError:
                continue
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def _text_size(
    draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont | ImageFont.ImageFont
) -> tuple[int, int, int, int]:
    """Return `(width, height, offset_x, offset_y)` for tight visual centering."""
    bbox = draw.textbbox((0, 0), text, font=font)
    return (bbox[2] - bbox[0], bbox[3] - bbox[1], bbox[0], bbox[1])


def _truncate_to_width(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.FreeTypeFont | ImageFont.ImageFont,
    max_width: int,
) -> str:
    if draw.textbbox((0, 0), text, font=font)[2] <= max_width:
        return text
    ellipsis = "…"
    lo, hi = 0, len(text)
    best = ellipsis
    while lo <= hi:
        mid = (lo + hi) // 2
        candidate = text[:mid].rstrip() + ellipsis
        if draw.textbbox((0, 0), candidate, font=font)[2] <= max_width:
            best = candidate
            lo = mid + 1
        else:
            hi = mid - 1
    return best


def _wrap_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.FreeTypeFont | ImageFont.ImageFont,
    max_width: int,
    max_lines: int,
) -> tuple[list[str], bool]:
    """Wrap text pixel-accurately into up to `max_lines`; returns `(lines, was_truncated)`."""
    words = text.split()
    if not words:
        return ([], False)

    lines: list[str] = []
    current = ""
    idx = 0
    while idx < len(words):
        word = words[idx]
        candidate = f"{current} {word}".strip()
        if draw.textbbox((0, 0), candidate, font=font)[2] <= max_width:
            current = candidate
            idx += 1
            continue

        if current:
            lines.append(current)
            current = ""
            if len(lines) == max_lines:
                remaining = " ".join(words[idx:])
                lines[-1] = _truncate_to_width(
                    draw, f"{lines[-1]} {remaining}", font, max_width
                )
                return (lines, True)
        else:
            # Single token wider than max_width
            if len(lines) + 1 == max_lines:
                remaining = " ".join(words[idx:])
                lines.append(_truncate_to_width(draw, remaining, font, max_width))
                return (lines, True)
            # Split word cleanly across lines
            cut = len(word)
            while cut > 1 and draw.textbbox((0, 0), word[:cut], font=font)[2] > max_width:
                cut -= 1
            lines.append(word[:cut])
            words[idx] = word[cut:]

    if current:
        lines.append(current)

    if len(lines) > max_lines:
        overflow = " ".join(lines[max_lines - 1 :])
        lines = lines[: max_lines - 1] + [
            _truncate_to_width(draw, overflow, font, max_width)
        ]
        return (lines, True)

    return (lines, False)


def _make_halftone_tile(
    pitch: int, radius: float, dot_rgba: tuple[int, int, int, int]
) -> Image.Image:
    """Create a 4x supersampled anti-aliased halftone tile."""
    scale = 4
    s = pitch * scale
    hi = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(hi)
    cx, cy = s / 2.0, s / 2.0
    r = radius * scale
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=dot_rgba)
    return hi.resize((pitch, pitch), Image.Resampling.LANCZOS)


def _apply_halftone_layer(
    canvas: Image.Image,
    box: tuple[int, int, int, int],
    pitch: int,
    radius: float,
    dot_rgba: tuple[int, int, int, int],
) -> None:
    tile = _make_halftone_tile(pitch, radius, dot_rgba)
    x1, y1, x2, y2 = box
    overlay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    for y in range(y1, y2, pitch):
        for x in range(x1, x2, pitch):
            overlay.paste(tile, (x, y))
    canvas.alpha_composite(overlay)


def _draw_crop_marks(canvas: Image.Image) -> None:
    """Draw editorial `+` registration marks in the four outer corners."""
    overlay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    mark_rgba = _hex_to_rgba(INK_COLOR, 110)
    arm = 8
    corners = [(20, 18), (WIDTH - 20, 18), (20, HEIGHT - 18), (WIDTH - 20, HEIGHT - 18)]
    for cx, cy in corners:
        d.line((cx - arm, cy, cx + arm, cy), fill=mark_rgba, width=2)
        d.line((cx, cy - arm, cx, cy + arm), fill=mark_rgba, width=2)
    canvas.alpha_composite(overlay)


def _create_paper_canvas() -> Image.Image:
    canvas = Image.new("RGBA", (WIDTH, HEIGHT), _hex_to_rgba(PAPER_COLOR))
    _apply_halftone_layer(
        canvas,
        (0, 0, WIDTH, HEIGHT),
        pitch=14,
        radius=1.55,
        dot_rgba=_hex_to_rgba(COBALT_COLOR, 36),
    )
    _draw_crop_marks(canvas)
    return canvas


def _draw_zine_deck(
    canvas: Image.Image, palette: TierPalette, spine_label: str
) -> None:
    """Draw the main stacked die-cut card deck with right collectible foil spine."""
    draw = ImageDraw.Draw(canvas)
    x1, y1, x2, y2 = CARD_BOX

    # Layer 1: deep ink drop shadow (+12, +12)
    draw.rounded_rectangle(
        (x1 + 12, y1 + 12, x2 + 12, y2 + 12),
        radius=CARD_RADIUS,
        fill=INK_COLOR,
    )

    # Layer 2: tier accent offset deck card (+6, +6)
    draw.rounded_rectangle(
        (x1 + 6, y1 + 6, x2 + 6, y2 + 6),
        radius=CARD_RADIUS,
        fill=palette.accent,
        outline=INK_COLOR,
        width=3,
    )

    # Layer 3: main white card + clipped foil spine on the right
    card_layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    cd = ImageDraw.Draw(card_layer)
    cd.rounded_rectangle(CARD_BOX, radius=CARD_RADIUS, fill=WHITE_COLOR)

    # Foil spine vertical gradient (soft -> accent -> soft) + subtle holo sheen
    spine_h = y2 - y1
    for dy in range(spine_h):
        pos = dy / max(spine_h - 1, 1)
        # Subtle symmetrical sheen wave peaking at middle
        t = 0.25 + 0.75 * (1.0 - abs(2.0 * pos - 1.0))
        rgb = _blend_rgb(palette.soft, palette.accent, t)
        cd.line((SPINE_X, y1 + dy, x2, y1 + dy), fill=(*rgb, 255))

    # Diagonal translucent foil shimmer bands inside the spine
    sheen = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sheen)
    sd.polygon(
        [(SPINE_X - 10, y1 + 115), (x2 + 10, y1 + 65), (x2 + 10, y1 + 105), (SPINE_X - 10, y1 + 155)],
        fill=(255, 255, 255, 65),
    )
    sd.polygon(
        [(SPINE_X - 10, y1 + 375), (x2 + 10, y1 + 325), (x2 + 10, y1 + 355), (SPINE_X - 10, y1 + 405)],
        fill=(255, 255, 255, 50),
    )
    card_layer = Image.alpha_composite(card_layer, sheen)

    # Vertical ink divider separating card body from foil spine
    cd = ImageDraw.Draw(card_layer)
    cd.line((SPINE_X, y1, SPINE_X, y2), fill=INK_COLOR, width=4)

    # Clip card surface + spine cleanly to the rounded card contour
    mask = Image.new("L", canvas.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle(CARD_BOX, radius=CARD_RADIUS, fill=255)
    canvas.paste(card_layer, (0, 0), mask)

    # Outer card ink border
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle(CARD_BOX, radius=CARD_RADIUS, outline=INK_COLOR, width=4)

    # Rotated vertical spine typography
    spine_font = _load_font(20, "mono")
    tmp_draw = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    tw, th, ox, oy = _text_size(tmp_draw, spine_label, spine_font)
    pad = 12
    txt_img = Image.new("RGBA", (tw + pad * 2, th + pad * 2), (0, 0, 0, 0))
    ImageDraw.Draw(txt_img).text(
        (pad - ox, pad - oy),
        spine_label,
        fill=_hex_to_rgba(palette.badge_ink),
        font=spine_font,
    )
    rotated = txt_img.rotate(90, expand=True, resample=Image.Resampling.BICUBIC)
    spine_cx = (SPINE_X + x2) // 2 + 1
    spine_cy = (y1 + y2) // 2
    canvas.alpha_composite(
        rotated, (spine_cx - rotated.width // 2, spine_cy - rotated.height // 2)
    )


def _draw_street_tape(canvas: Image.Image, center_x: int, top_y: int) -> None:
    """Draw translucent torn masking tape holding down the top edge of the poster."""
    w, h = 136, 34
    tape = Image.new("RGBA", (w + 16, h + 16), (0, 0, 0, 0))
    td = ImageDraw.Draw(tape)

    # Slight torn edges on left and right
    poly = [
        (10, 6),
        (w + 4, 6),
        (w + 7, 13),
        (w + 2, 20),
        (w + 6, 27),
        (w + 3, h + 4),
        (10, h + 4),
        (6, 29),
        (11, 21),
        (7, 14),
    ]
    shadow_poly = [(px + 1, py + 4) for px, py in poly]
    td.polygon(shadow_poly, fill=_hex_to_rgba(INK_COLOR, 48))
    td.polygon(poly, fill=(246, 238, 206, 224))

    # Paper fiber ribs rendered at the same opacity so alpha stays uniform
    for rx in range(16, w, 8):
        td.line((rx, 8, rx, h + 2), fill=(224, 214, 178, 224), width=1)
    td.line((11, 8, w + 2, 8), fill=(252, 248, 232, 232), width=2)

    rotated = tape.rotate(-4.5, expand=True, resample=Image.Resampling.BICUBIC)
    canvas.alpha_composite(
        rotated, (center_x - rotated.width // 2, top_y - rotated.height // 2 + 2)
    )


def _draw_missing_poster(
    canvas: Image.Image,
    box: tuple[int, int, int, int],
    radius: int,
    fallback_title: str = "KOCKERS",
    fallback_sub: str = "RATINGS // ZINE",
) -> None:
    """Draw a stylized cobalt-and-lime halftone fallback poster."""
    x1, y1, x2, y2 = box
    w, h = x2 - x1, y2 - y1
    poster = Image.new("RGBA", (w, h), _hex_to_rgba(COBALT_COLOR))
    _apply_halftone_layer(
        poster, (0, 0, w, h), pitch=14, radius=1.8, dot_rgba=_hex_to_rgba(LIME_COLOR, 95)
    )
    pd = ImageDraw.Draw(poster)

    # Diagonal deep cobalt corner accents
    pd.polygon([(0, 0), (w, 0), (w, 64), (0, 112)], fill=_hex_to_rgba(COBALT_DEEP_COLOR, 175))
    pd.polygon([(0, h - 96), (w, h - 54), (w, h), (0, h)], fill=_hex_to_rgba(COBALT_DEEP_COLOR, 175))

    # Center lime die-cut sticker band
    band_h = 84
    by1 = h // 2 - band_h // 2 - 8
    by2 = by1 + band_h
    pd.rectangle((14, by1 + 6, w - 8, by2 + 6), fill=INK_COLOR)
    pd.rectangle((10, by1, w - 12, by2), fill=LIME_COLOR, outline=INK_COLOR, width=3)

    f_logo = _load_font(64 if len(fallback_title) <= 4 else 44, "display")
    lw, lh, lox, loy = _text_size(pd, fallback_title, f_logo)
    if lw > w - 36:
        f_logo = _load_font(34, "display")
        lw, lh, lox, loy = _text_size(pd, fallback_title, f_logo)
    pd.text(
        ((w - lw) // 2 - lox, by1 + (band_h - lh) // 2 - loy),
        fallback_title,
        fill=INK_COLOR,
        font=f_logo,
    )

    f_sub = _load_font(16, "mono")
    sw, sh, sox, soy = _text_size(pd, fallback_sub, f_sub)
    pd.rounded_rectangle(
        ((w - sw) // 2 - 14, by2 + 22, (w + sw) // 2 + 14, by2 + 22 + sh + 16),
        radius=18,
        fill=WHITE_COLOR,
        outline=INK_COLOR,
        width=2,
    )
    pd.text(
        ((w - sw) // 2 - sox, by2 + 30 - soy),
        fallback_sub,
        fill=INK_COLOR,
        font=f_sub,
    )

    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w, h), radius=radius, fill=255)
    canvas.paste(poster, (x1, y1), mask)


_DEFAULT_VERCEL_BLOB_BASE = "https://mwsmkvi2ckom8vlo.public.blob.vercel-storage.com"


def _resolve_media_reference(ref: str | None) -> str | None:
    if not ref:
        return None
    clean = ref.strip()
    if not clean:
        return None
    if clean.startswith("/storage/"):
        rel = clean[len("/storage/") :].lstrip("/\\")
        return rel or None
    if clean.startswith("/media/"):
        rel = clean[len("/media/") :].lstrip("/\\")
        if not rel:
            return None
        if _resolve_storage_file(rel) is not None:
            return rel
        return f"{_DEFAULT_VERCEL_BLOB_BASE}/{rel.replace('\\', '/')}"
    return clean


def _resolve_storage_file(rel_path: str | None) -> Path | None:
    if not rel_path:
        return None
    clean_rel = rel_path.split("?", 1)[0].lstrip("/\\")
    if not clean_rel:
        return None
    root = settings.storage_path.resolve()
    candidate = (root / clean_rel).resolve()
    if candidate.is_relative_to(root) and candidate.is_file():
        return candidate
    return None


def _is_allowed_remote_blob_url(url: str) -> bool:
    parsed = urlparse(url)
    host = (parsed.hostname or "").lower()
    return parsed.scheme == "https" and (
        host == "public.blob.vercel-storage.com"
        or host.endswith(".public.blob.vercel-storage.com")
    )


def _load_remote_blob_image(url: str) -> Image.Image | None:
    if not _is_allowed_remote_blob_url(url):
        return None
    max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    try:
        with httpx.Client(timeout=3.0, follow_redirects=False) as client:
            with client.stream("GET", url) as resp:
                resp.raise_for_status()
                raw_len = resp.headers.get("content-length")
                if raw_len is not None:
                    try:
                        if int(raw_len) > max_bytes:
                            return None
                    except ValueError:
                        pass
                buf = bytearray()
                for chunk in resp.iter_bytes(65536):
                    buf.extend(chunk)
                    if len(buf) > max_bytes:
                        return None
        with Image.open(BytesIO(buf)) as img:
            img.load()
            return ImageOps.exif_transpose(img).convert("RGBA")
    except (
        httpx.HTTPError,
        OSError,
        UnidentifiedImageError,
        Image.DecompressionBombError,
        ValueError,
    ) as exc:
        logger.warning("Failed to fetch remote OG image %s: %s", url, exc)
        return None


def _paste_sticker_poster(
    canvas: Image.Image,
    rel_path: str | None,
    box: tuple[int, int, int, int],
    radius: int = 22,
    fallback_title: str = "KOCKERS",
    fallback_sub: str = "RATINGS // ZINE",
) -> None:
    x1, y1, x2, y2 = box
    w, h = x2 - x1, y2 - y1
    draw = ImageDraw.Draw(canvas)

    # Hard offset ink shadow
    draw.rounded_rectangle(
        (x1 + 7, y1 + 7, x2 + 7, y2 + 7), radius=radius, fill=INK_COLOR
    )

    loaded = False
    clean_ref = _resolve_media_reference(rel_path) or ""
    if clean_ref.startswith(("https://", "http://")):
        remote_img = _load_remote_blob_image(clean_ref)
        if remote_img is not None:
            try:
                fitted = ImageOps.fit(
                    remote_img, (w, h), method=Image.Resampling.LANCZOS
                )
                mask = Image.new("L", (w, h), 0)
                ImageDraw.Draw(mask).rounded_rectangle(
                    (0, 0, w, h), radius=radius, fill=255
                )
                canvas.paste(fitted, (x1, y1), mask)
                loaded = True
            except OSError:
                loaded = False
    else:
        file_path = _resolve_storage_file(rel_path)
        if file_path is not None:
            try:
                with Image.open(file_path) as img:
                    fitted = ImageOps.fit(
                        ImageOps.exif_transpose(img).convert("RGBA"),
                        (w, h),
                        method=Image.Resampling.LANCZOS,
                    )
                    mask = Image.new("L", (w, h), 0)
                    ImageDraw.Draw(mask).rounded_rectangle(
                        (0, 0, w, h), radius=radius, fill=255
                    )
                    canvas.paste(fitted, (x1, y1), mask)
                    loaded = True
            except OSError:
                loaded = False

    if not loaded:
        _draw_missing_poster(canvas, box, radius, fallback_title, fallback_sub)

    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle(box, radius=radius, outline=INK_COLOR, width=4)
    _draw_street_tape(canvas, (x1 + x2) // 2, y1)


def _draw_diecut_pill(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    text: str,
    font: ImageFont.FreeTypeFont | ImageFont.ImageFont,
    fill: str = LIME_COLOR,
    ink: str = INK_COLOR,
    pad_x: int = 18,
    pad_y: int = 9,
) -> tuple[int, int, int, int]:
    """Draw a double-bordered die-cut sticker pill and return its outer bounding box."""
    tw, th, ox, oy = _text_size(draw, text, font)
    pw = tw + pad_x * 2
    ph = max(36, th + pad_y * 2)
    r = ph // 2
    box = (x, y, x + pw, y + ph)

    # Hard offset ink shadow
    draw.rounded_rectangle((x + 4, y + 4, x + pw + 4, y + ph + 4), radius=r, fill=INK_COLOR)
    # Outer ink ring -> white sticker gap -> inner ink outline + colored fill
    draw.rounded_rectangle(
        (x - 4, y - 4, x + pw + 4, y + ph + 4), radius=r + 4, fill=INK_COLOR
    )
    draw.rounded_rectangle(
        (x - 2, y - 2, x + pw + 2, y + ph + 2), radius=r + 2, fill=WHITE_COLOR
    )
    draw.rounded_rectangle(box, radius=r, fill=fill, outline=INK_COLOR, width=2)

    draw.text((x + pad_x - ox, y + (ph - th) // 2 - oy), text, fill=ink, font=font)
    return box


def _draw_street_pill(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    fill: str,
    outline: str = INK_COLOR,
    border_width: int = 3,
    shadow_offset: tuple[int, int] = (5, 5),
    radius: int | None = None,
) -> None:
    x1, y1, x2, y2 = box
    r = radius if radius is not None else (y2 - y1) // 2
    sx, sy = shadow_offset
    if sx or sy:
        draw.rounded_rectangle(
            (x1 + sx, y1 + sy, x2 + sx, y2 + sy), radius=r, fill=INK_COLOR
        )
    draw.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=border_width)


def _draw_smooth_curve(
    draw: ImageDraw.ImageDraw,
    pts: list[tuple[float, float]],
    color: str,
    width: int,
) -> None:
    if len(pts) >= 2:
        draw.line(pts, fill=color, width=width, joint="curve")
    cap_r = width / 2.0
    for px, py in (pts[0], pts[-1]):
        draw.ellipse((px - cap_r, py - cap_r, px + cap_r, py + cap_r), fill=color)


def _quad_bezier(
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    steps: int = 24,
) -> list[tuple[float, float]]:
    result: list[tuple[float, float]] = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        x = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
        y = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
        result.append((x, y))
    return result


def _draw_graffiti_underline(
    canvas: Image.Image,
    x: int,
    y: int,
    width: int,
    primary_color: str = LIME_COLOR,
    secondary_color: str = INK_COLOR,
) -> int:
    """Draw the signature dual arched graffiti underline with anti-aliased 3x supersampling."""
    w1 = max(140, min(width, 360))
    w2 = int(w1 * 0.72)
    scale = 3
    box_w = w1 + 24
    box_h = 26
    hi = Image.new("RGBA", (box_w * scale, box_h * scale), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hi)

    def scaled_pts(pts: list[tuple[float, float]]) -> list[tuple[float, float]]:
        return [(px * scale, py * scale) for px, py in pts]

    pts1 = scaled_pts(_quad_bezier((6, 9), (6 + w1 * 0.48, 3), (6 + w1, 8)))
    _draw_smooth_curve(hd, pts1, primary_color, width=6 * scale)

    pts2 = scaled_pts(_quad_bezier((16, 17), (16 + w2 * 0.52, 12), (16 + w2, 16)))
    _draw_smooth_curve(hd, pts2, secondary_color, width=3 * scale)

    smooth = hi.resize((box_w, box_h), Image.Resampling.LANCZOS)
    canvas.alpha_composite(smooth, (x - 6, y - 6))
    return y + 14


def _draw_quote_card(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    max_width: int,
    text: str,
    font: ImageFont.FreeTypeFont | ImageFont.ImageFont,
    max_lines: int = 2,
    pad_x: int = 20,
    pad_y: int = 12,
    line_gap: int = 5,
    min_line_h: int = 24,
) -> int:
    """Render a rounded quote card in `#E6EEFF` with `#0B1536` outline and return bottom Y."""
    lines, _ = _wrap_text(draw, text, font, max_width - pad_x * 2, max_lines=max_lines)
    if not lines:
        return y

    line_metrics = [_text_size(draw, ln, font) for ln in lines]
    line_h = max(min_line_h, max(m[1] for m in line_metrics) + 4)
    box_h = pad_y * 2 + len(lines) * line_h + max(0, len(lines) - 1) * line_gap
    box = (x, y, x + max_width, y + box_h)

    _draw_street_pill(
        draw,
        box,
        fill=PAPER_SOFT_COLOR,
        outline=INK_COLOR,
        border_width=2,
        shadow_offset=(4, 4),
        radius=22,
    )

    cur_y = y + pad_y
    for line, (_, lh, ox, oy) in zip(lines, line_metrics):
        draw.text((x + pad_x - ox, cur_y + (line_h - lh) // 2 - oy), line, fill=INK_COLOR, font=font)
        cur_y += line_h + line_gap

    return y + box_h


def _draw_footer(
    draw: ImageDraw.ImageDraw,
    left_x: int,
    right_x: int,
    footer_y: int,
    left_text: str,
    accent: str,
) -> None:
    """Draw footer author/count tag on the left and kockers-ratings badge on the right."""
    f_brand = _load_font(15, "mono")
    brand_txt = "kockers-ratings"
    bw, bh, box_ox, box_oy = _text_size(draw, brand_txt, f_brand)
    pill_w = bw + 28
    pill_h = 34
    pill_x = right_x - pill_w
    pill_y = footer_y + 2

    _draw_street_pill(
        draw,
        (pill_x, pill_y, right_x, pill_y + pill_h),
        fill=WHITE_COLOR,
        outline=INK_COLOR,
        border_width=2,
        shadow_offset=(3, 3),
    )
    draw.text(
        (pill_x + 14 - box_ox, pill_y + (pill_h - bh) // 2 - box_oy),
        brand_txt,
        fill=INK_COLOR,
        font=f_brand,
    )

    # Left label with circular leading dot
    dot_d = 12
    dot_y = footer_y + (38 - dot_d) // 2
    draw.ellipse(
        (left_x, dot_y, left_x + dot_d, dot_y + dot_d),
        fill=accent,
        outline=INK_COLOR,
        width=2,
    )
    f_left = _load_font(18, "bold")
    text_x = left_x + dot_d + 11
    max_left_w = max(80, pill_x - text_x - 16)
    safe_left = _truncate_to_width(draw, left_text, f_left, max_left_w)
    _, lh, lox, loy = _text_size(draw, safe_left, f_left)
    draw.text(
        (text_x - lox, footer_y + (38 - lh) // 2 - loy),
        safe_left,
        fill=INK_COLOR,
        font=f_left,
    )


def _fit_title_lines(
    draw: ImageDraw.ImageDraw,
    title: str,
    max_width: int,
    sizes: tuple[int, ...] = (38, 32, 26),
) -> tuple[list[str], ImageFont.FreeTypeFont | ImageFont.ImageFont]:
    clean_title = strip_markdown(title) or "Kockers Rating"
    for size in sizes:
        font = _load_font(size, "display")
        lines, truncated = _wrap_text(draw, clean_title, font, max_width, max_lines=2)
        if not truncated:
            return (lines, font)
    fallback_font = _load_font(sizes[-1], "display")
    lines, _ = _wrap_text(draw, clean_title, fallback_font, max_width, max_lines=2)
    return (lines, fallback_font)


_CRITERIA_OG_SPEC: tuple[tuple[str, str, int], ...] = (
    ("idea", "Идея", 5),
    ("quality", "Качество", 5),
    ("emotion", "Эмоции", 5),
    ("structure", "Структура", 5),
    ("meaning", "Смысл", 5),
    ("re_experience", "Повтор", 5),
    ("impression", "Впечатление", 10),
)


def _draw_rank_icon(
    canvas: Image.Image,
    x: int,
    y: int,
    size: int,
    rank_key: str,
    palette: TierPalette,
) -> None:
    """Draw a crisp 3x-supersampled geometric tier icon using Pillow primitives."""
    scale = 3
    s = size * scale
    hi = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(hi)
    sw = max(2, round(1.8 * scale))

    def sc(pts: list[tuple[float, float]]) -> list[tuple[float, float]]:
        return [(px * s / 20.0, py * s / 20.0) for px, py in pts]

    key = (rank_key or "").strip().lower()
    if key == "diamond":
        d.polygon(
            sc([(5.0, 3.0), (15.0, 3.0), (18.5, 8.2), (10.0, 17.8), (1.5, 8.2)]),
            fill=palette.accent,
            outline=INK_COLOR,
            width=sw,
        )
        d.line(sc([(1.8, 8.2), (18.2, 8.2)]), fill=INK_COLOR, width=max(2, sw - 1))
        d.line(sc([(6.5, 8.2), (10.0, 17.5)]), fill=INK_COLOR, width=max(2, sw - 1))
        d.line(sc([(13.5, 8.2), (10.0, 17.5)]), fill=INK_COLOR, width=max(2, sw - 1))
    elif key == "platinum":
        d.polygon(
            sc([
                (10.0, 1.8),
                (12.6, 7.4),
                (18.2, 10.0),
                (12.6, 12.6),
                (10.0, 18.2),
                (7.4, 12.6),
                (1.8, 10.0),
                (7.4, 7.4),
            ]),
            fill=palette.accent,
            outline=INK_COLOR,
            width=sw,
        )
    elif key == "gold":
        d.polygon(
            sc([
                (2.2, 15.8),
                (2.2, 6.2),
                (6.8, 10.2),
                (10.0, 3.2),
                (13.2, 10.2),
                (17.8, 6.2),
                (17.8, 15.8),
            ]),
            fill=palette.accent,
            outline=INK_COLOR,
            width=sw,
        )
    elif key == "silver":
        d.polygon(
            sc([(3.0, 2.8), (17.0, 2.8), (17.0, 10.2), (10.0, 17.6), (3.0, 10.2)]),
            fill=palette.accent,
            outline=INK_COLOR,
            width=sw,
        )
        d.line(sc([(10.0, 3.2), (10.0, 17.0)]), fill=INK_COLOR, width=max(2, sw - 1))
    elif key == "bronze":
        pad = 2.5 * s / 20.0
        d.ellipse((pad, pad, s - pad, s - pad), fill=palette.accent, outline=INK_COLOR, width=sw)
        in_pad = 6.5 * s / 20.0
        d.ellipse((in_pad, in_pad, s - in_pad, s - in_pad), fill=WHITE_COLOR, outline=INK_COLOR, width=max(2, sw - 1))
    elif key == "dirt":
        d.polygon(
            sc([(2.5, 15.8), (2.2, 10.5), (6.0, 5.2), (12.2, 4.0), (17.2, 8.2), (17.8, 15.8)]),
            fill=palette.accent,
            outline=INK_COLOR,
            width=sw,
        )
    else:
        pad = 3.0 * s / 20.0
        d.ellipse((pad, pad, s - pad, s - pad), fill=WHITE_COLOR, outline=INK_COLOR, width=sw)
        d.line(sc([(6.0, 10.0), (14.0, 10.0)]), fill=INK_COLOR, width=sw)

    smooth = hi.resize((size, size), Image.Resampling.LANCZOS)
    canvas.alpha_composite(smooth, (x, y))


def _extract_criteria_values(
    criteria: Mapping[str, Any] | Any | None,
) -> list[tuple[str, float, int]]:
    if criteria is None:
        return []
    rows: list[tuple[str, float, int]] = []
    for key, label, max_val in _CRITERIA_OG_SPEC:
        raw = criteria.get(key) if isinstance(criteria, Mapping) else getattr(criteria, key, None)
        if raw is None:
            continue
        try:
            num = float(raw)
        except (TypeError, ValueError):
            continue
        if num <= 0:
            continue
        rows.append((label, max(0.0, min(float(max_val), num)), max_val))
    return rows


def _format_criterion_num(val: float) -> str:
    rounded = round(val, 1)
    if abs(rounded - round(rounded)) < 1e-6:
        return str(int(round(rounded)))
    return f"{rounded:.1f}"


def _draw_criteria_grid(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    max_width: int,
    avail_h: int,
    criteria_rows: list[tuple[str, float, int]],
    palette: TierPalette,
    *,
    framed: bool,
    spacious: bool = False,
) -> int:
    """Render a 2-column mini-scale grid for the 7 criteria and return bottom Y."""
    if not criteria_rows or avail_h < 76:
        return y

    row_count = (len(criteria_rows) + 1) // 2
    pad_x = 18 if framed else 4
    pad_y = 16 if (framed and spacious and avail_h >= 160) else (12 if (framed and avail_h >= 130) else (8 if framed else 2))
    row_gap = 12 if (spacious and avail_h >= 160) else (8 if avail_h >= 138 else (5 if avail_h >= 112 else 3))
    usable_h = avail_h - pad_y * 2 - row_gap * (row_count - 1)
    max_row_h = 32 if spacious else 25
    row_h = max(17, min(max_row_h, usable_h // row_count))
    box_h = pad_y * 2 + row_count * row_h + row_gap * (row_count - 1)

    if framed:
        _draw_street_pill(
            draw,
            (x, y, x + max_width, y + box_h),
            fill=PAPER_SOFT_COLOR,
            outline=INK_COLOR,
            border_width=2,
            shadow_offset=(4, 4),
            radius=22,
        )

    inner_x = x + pad_x
    inner_w = max_width - pad_x * 2
    col_gap = 22
    cell_w = (inner_w - col_gap) // 2

    label_size = 14 if row_h >= 25 else (13 if row_h >= 21 else 12)
    val_size = 14 if row_h >= 25 else (13 if row_h >= 21 else 12)
    f_lbl = _load_font(label_size, "bold")
    f_val = _load_font(val_size, "mono")

    label_w = 114
    val_w = 34
    bar_gap = 8
    bar_h = 12 if row_h >= 25 else (10 if row_h >= 21 else 9)
    bar_fill = palette.accent if palette.accent != TIER_PALETTES["unrated"].accent else LIME_COLOR

    is_odd_last = len(criteria_rows) % 2 == 1
    for idx, (label, val, max_val) in enumerate(criteria_rows):
        is_spanning_last = is_odd_last and idx == len(criteria_rows) - 1
        col_idx = 0 if is_spanning_last else idx % 2
        row_idx = idx // 2
        cx = inner_x + col_idx * (cell_w + col_gap)
        cur_w = inner_w if is_spanning_last else cell_w
        cy = y + pad_y + row_idx * (row_h + row_gap)

        # Label
        safe_lbl = _truncate_to_width(draw, label, f_lbl, label_w - 4)
        _, lh, lox, loy = _text_size(draw, safe_lbl, f_lbl)
        draw.text(
            (cx - lox, cy + (row_h - lh) // 2 - loy),
            safe_lbl,
            fill=INK_COLOR,
            font=f_lbl,
        )

        # Capsule bar
        bx1 = cx + label_w
        bx2 = cx + cur_w - val_w - bar_gap
        by1 = cy + (row_h - bar_h) // 2
        by2 = by1 + bar_h
        br = bar_h // 2
        draw.rounded_rectangle(
            (bx1, by1, bx2, by2),
            radius=br,
            fill=WHITE_COLOR if framed else PAPER_SOFT_COLOR,
            outline=INK_COLOR,
            width=2,
        )
        ratio = max(0.0, min(1.0, val / float(max_val))) if max_val > 0 else 0.0
        fill_span = int(round((bx2 - bx1 - 4) * ratio))
        if fill_span >= 4:
            fx2 = min(bx2 - 2, bx1 + 2 + fill_span)
            draw.rounded_rectangle(
                (bx1 + 2, by1 + 2, fx2, by2 - 2),
                radius=max(1, (bar_h - 4) // 2),
                fill=bar_fill,
            )

        # Numeric value right-aligned
        val_txt = _format_criterion_num(val)
        vw, vh, vox, voy = _text_size(draw, val_txt, f_val)
        draw.text(
            (cx + cur_w - vw - vox, cy + (row_h - vh) // 2 - voy),
            val_txt,
            fill=INK_COLOR,
            font=f_val,
        )

    return y + box_h


def _format_ratings_count_ru(count: int) -> str:
    if count <= 0:
        return "Нет оценок"
    n = abs(count) % 100
    n1 = n % 10
    if 11 <= n <= 19:
        word = "оценок"
    elif n1 == 1:
        word = "оценка"
    elif 2 <= n1 <= 4:
        word = "оценки"
    else:
        word = "оценок"
    return f"{count} {word}"


def render_rating_og(
    title: str,
    score: float | None,
    rank: str,
    username: str,
    excerpt: str | None = None,
    cover_rel_path: str | None = None,
    *,
    badge_text: str = "KOCKERS // Оценка",
    footer_label: str | None = None,
    category_name: str | None = None,
    subcategory_name: str | None = None,
    criteria: Mapping[str, Any] | Any | None = None,
    ratings_count: int | None = None,
) -> bytes:
    """Render a 1200x630 OG card PNG for a specific rating or item."""
    is_unrated = score is None or (rank or "").strip().lower() == "unrated"
    resolved_rank = "unrated" if is_unrated else rank
    rank_label, palette = _get_palette(resolved_rank)
    spine_rank = "UNRATED" if is_unrated else rank_label

    canvas = _create_paper_canvas()
    _draw_zine_deck(canvas, palette, f"{spine_rank} // KOCKERS")

    # Left sticker poster
    _paste_sticker_poster(
        canvas,
        cover_rel_path,
        box=(78, 83, 388, 533),
        radius=22,
        fallback_title="KOCKERS",
        fallback_sub="RATINGS // ZINE",
    )

    draw = ImageDraw.Draw(canvas)
    col_x = 426
    col_right = 1054
    col_w = col_right - col_x

    # 1. Top die-cut accent badge + optional category/subcategory pill
    f_badge = _load_font(15, "mono")
    badge_box = _draw_diecut_pill(
        draw, col_x, 76, badge_text.upper(), f_badge, fill=LIME_COLOR, pad_x=16, pad_y=7
    )

    cat_parts = [
        strip_markdown(part).upper()
        for part in (category_name, subcategory_name)
        if part and strip_markdown(part)
    ]
    if len(cat_parts) == 2 and cat_parts[0] == cat_parts[1]:
        cat_parts = [cat_parts[0]]
    cat_text = " · ".join(cat_parts)
    if cat_text:
        cat_x = badge_box[2] + 14
        max_cat_w = col_right - cat_x
        if max_cat_w >= 96:
            f_cat = _load_font(13, "mono")
            cat_pad_x = 14
            safe_cat = _truncate_to_width(draw, cat_text, f_cat, max_cat_w - cat_pad_x * 2)
            cw, ch, cox, coy = _text_size(draw, safe_cat, f_cat)
            cat_h = 32
            cat_w = cw + cat_pad_x * 2
            cat_y = badge_box[1] + ((badge_box[3] - badge_box[1]) - cat_h) // 2
            _draw_street_pill(
                draw,
                (cat_x, cat_y, cat_x + cat_w, cat_y + cat_h),
                fill=PAPER_SOFT_COLOR,
                outline=INK_COLOR,
                border_width=2,
                shadow_offset=(3, 3),
            )
            draw.text(
                (cat_x + cat_pad_x - cox, cat_y + (cat_h - ch) // 2 - coy),
                safe_cat,
                fill=INK_COLOR,
                font=f_cat,
            )

    # 2. Title + signature double underline
    title_y = badge_box[3] + 16
    title_lines, f_title = _fit_title_lines(draw, title, col_w, sizes=(38, 32, 26))
    last_line_w = 180
    cur_y = title_y
    line_gap = 6
    for ln in title_lines:
        lw, lh, lox, loy = _text_size(draw, ln, f_title)
        draw.text((col_x - lox, cur_y - loy), ln, fill=INK_COLOR, font=f_title)
        last_line_w = lw
        cur_y += lh + line_gap

    underline_y = cur_y - line_gap + 7
    underline_bottom = _draw_graffiti_underline(
        canvas,
        col_x,
        underline_y,
        width=last_line_w,
        primary_color=LIME_COLOR if is_unrated else palette.accent,
        secondary_color=INK_COLOR,
    )
    draw = ImageDraw.Draw(canvas)

    # 3. Hero Score Pill + Rank Pill
    score_y = underline_bottom + 14
    score_str = "—" if is_unrated else f"{float(score):.2f}"
    slash_str = "/ 25"
    f_score = _load_font(44, "display")
    f_slash = _load_font(20, "mono")

    sb = draw.textbbox((0, 0), score_str, font=f_score, anchor="ls")
    slb = draw.textbbox((0, 0), slash_str, font=f_slash, anchor="ls")
    score_w = sb[2] - sb[0]
    slash_w = slb[2] - slb[0]
    inner_gap = 8
    score_pad_x = 22
    ascent = max(-sb[1], -slb[1])
    descent = max(sb[3], slb[3], 0)
    score_pill_h = max(62, ascent + descent + 24)
    score_pill_w = score_pad_x * 2 + score_w + inner_gap + slash_w

    _draw_street_pill(
        draw,
        (col_x, score_y, col_x + score_pill_w, score_y + score_pill_h),
        fill=palette.accent,
        outline=INK_COLOR,
        border_width=3,
        shadow_offset=(4, 4),
    )

    baseline_y = score_y + (score_pill_h + ascent - descent) // 2
    draw.text(
        (col_x + score_pad_x - sb[0], baseline_y),
        score_str,
        fill=palette.badge_ink,
        font=f_score,
        anchor="ls",
    )
    draw.text(
        (col_x + score_pad_x + score_w + inner_gap - slb[0], baseline_y),
        slash_str,
        fill=palette.badge_ink,
        font=f_slash,
        anchor="ls",
    )

    # Rank pill with geometric icon
    rank_x = col_x + score_pill_w + 16
    avail_rank_w = col_right - rank_x
    icon_size = 20
    icon_gap = 9
    rank_pad_x = 18
    f_rank = _load_font(20, "mono")
    for r_sz in (20, 17, 15):
        cand_font = _load_font(r_sz, "mono")
        rw_cand, _, _, _ = _text_size(draw, rank_label, cand_font)
        if rank_pad_x * 2 + icon_size + icon_gap + rw_cand <= avail_rank_w:
            f_rank = cand_font
            break

    safe_rank_text = _truncate_to_width(
        draw, rank_label, f_rank, max(40, avail_rank_w - rank_pad_x * 2 - icon_size - icon_gap)
    )
    rw, rh, rox, roy = _text_size(draw, safe_rank_text, f_rank)
    rank_pill_w = rank_pad_x * 2 + icon_size + icon_gap + rw
    rank_pill_h = 50
    rank_y = score_y + (score_pill_h - rank_pill_h) // 2

    if rank_x + rank_pill_w <= col_right:
        _draw_street_pill(
            draw,
            (rank_x, rank_y, rank_x + rank_pill_w, rank_y + rank_pill_h),
            fill=palette.soft,
            outline=INK_COLOR,
            border_width=3,
            shadow_offset=(4, 4),
        )
        _draw_rank_icon(
            canvas,
            rank_x + rank_pad_x,
            rank_y + (rank_pill_h - icon_size) // 2,
            icon_size,
            resolved_rank,
            palette,
        )
        draw = ImageDraw.Draw(canvas)
        draw.text(
            (rank_x + rank_pad_x + icon_size + icon_gap - rox, rank_y + (rank_pill_h - rh) // 2 - roy),
            safe_rank_text,
            fill=palette.badge_ink,
            font=f_rank,
        )

    # 4. Middle zone: Quote card and/or 7-criteria mini-scale grid
    footer_y = 506
    mid_top = score_y + score_pill_h + 14
    avail_h = footer_y - mid_top - 10

    clean_excerpt = strip_markdown(excerpt)
    criteria_rows = _extract_criteria_values(criteria)

    if clean_excerpt and criteria_rows and avail_h >= 150:
        quote_pad_y = 10 if avail_h < 200 else 12
        quote_gap = 10 if avail_h < 200 else 12
        quote_bottom = _draw_quote_card(
            draw,
            col_x,
            mid_top,
            col_w,
            clean_excerpt,
            _load_font(19, "body"),
            max_lines=2,
            pad_x=18,
            pad_y=quote_pad_y,
            line_gap=4,
            min_line_h=22,
        )
        crit_y = quote_bottom + quote_gap
        crit_avail_h = footer_y - crit_y - 10
        _draw_criteria_grid(
            draw,
            col_x,
            crit_y,
            col_w,
            crit_avail_h,
            criteria_rows,
            palette,
            framed=crit_avail_h >= 106,
        )
    elif criteria_rows and avail_h >= 84:
        _draw_criteria_grid(
            draw,
            col_x,
            mid_top,
            col_w,
            avail_h,
            criteria_rows,
            palette,
            framed=True,
            spacious=True,
        )
    elif clean_excerpt and avail_h >= 48:
        max_lines = 3 if avail_h >= 124 else (2 if avail_h >= 78 else 1)
        _draw_quote_card(
            draw,
            col_x,
            mid_top,
            col_w,
            clean_excerpt,
            _load_font(19, "body"),
            max_lines=max_lines,
            pad_x=20,
            pad_y=13,
            line_gap=5,
            min_line_h=24,
        )

    # 5. Footer row
    clean_user = strip_markdown(username) or "critic"
    if footer_label:
        resolved_footer = footer_label
    elif ratings_count is not None:
        resolved_footer = _format_ratings_count_ru(ratings_count)
    else:
        resolved_footer = f"@{clean_user}"
    _draw_footer(draw, col_x, col_right, footer_y, resolved_footer, accent=LIME_COLOR)

    buf = BytesIO()
    canvas.convert("RGB").save(buf, format="PNG", optimize=True)
    return buf.getvalue()


def render_user_og(
    username: str,
    card_theme: str,
    ratings_count: int,
    avg_score: float,
    bio: str | None = None,
    avatar_url: str | None = None,
) -> bytes:
    """Render a 1200x630 OG card PNG for a public user profile."""
    theme_label, palette = _get_palette(card_theme)
    canvas = _create_paper_canvas()
    _draw_zine_deck(canvas, palette, f"{theme_label} // PASS")

    avatar_ref = _resolve_media_reference(avatar_url)

    clean_user = strip_markdown(username) or "critic"
    initial = clean_user[:1].upper() or "K"
    _paste_sticker_poster(
        canvas,
        avatar_ref,
        box=(78, 153, 388, 463),
        radius=26,
        fallback_title=f"@{initial}",
        fallback_sub="CRITIC // PASS",
    )

    draw = ImageDraw.Draw(canvas)
    col_x = 426
    col_right = 1054
    col_w = col_right - col_x

    # 1. Top die-cut badge
    f_badge = _load_font(15, "mono")
    badge_box = _draw_diecut_pill(
        draw, col_x, 76, "KOCKERS // Профиль".upper(), f_badge, fill=LIME_COLOR, pad_x=16, pad_y=7
    )

    # 2. Username on 1 crisp line with auto-shrinking font
    handle = f"@{clean_user}"
    f_name = _load_font(42, "display")
    for sz in (42, 36, 30, 26):
        cand_font = _load_font(sz, "display")
        if draw.textbbox((0, 0), handle, font=cand_font)[2] <= col_w:
            f_name = cand_font
            break
    handle = _truncate_to_width(draw, handle, f_name, col_w)
    hw, hh, hox, hoy = _text_size(draw, handle, f_name)
    name_y = badge_box[3] + 20
    draw.text((col_x - hox, name_y - hoy), handle, fill=INK_COLOR, font=f_name)

    underline_bottom = _draw_graffiti_underline(
        canvas,
        col_x,
        name_y + hh + 8,
        width=hw,
        primary_color=palette.accent,
        secondary_color=INK_COLOR,
    )
    draw = ImageDraw.Draw(canvas)

    # 3. Optional Bio card
    cursor_y = underline_bottom + 16
    clean_bio = strip_markdown(bio)
    if clean_bio:
        bio_bottom = _draw_quote_card(
            draw,
            col_x,
            cursor_y,
            col_w,
            clean_bio,
            _load_font(19, "regular"),
            max_lines=2,
        )
        cursor_y = bio_bottom + 18
    else:
        cursor_y += 14

    # 4. Two side-by-side stat pills
    footer_y = 506
    stat_gap = 20
    stat_w = (col_w - stat_gap) // 2
    stat_h = min(116, max(94, footer_y - cursor_y - 20))
    stat_y = cursor_y

    f_stat = _load_font(40, "display")
    f_slash = _load_font(20, "mono")
    f_lbl = _load_font(15, "mono")

    baseline_y = stat_y + 54

    # Left stat pill: Ratings count
    _draw_street_pill(
        draw,
        (col_x, stat_y, col_x + stat_w, stat_y + stat_h),
        fill=palette.soft,
        outline=INK_COLOR,
        border_width=3,
        shadow_offset=(4, 4),
        radius=24,
    )
    cnt_str = str(ratings_count)
    cb = draw.textbbox((0, 0), cnt_str, font=f_stat, anchor="ls")
    draw.text(
        (col_x + 26 - cb[0], baseline_y),
        cnt_str,
        fill=INK_COLOR,
        font=f_stat,
        anchor="ls",
    )
    _, _, lox, loy = _text_size(draw, "Оценок".upper(), f_lbl)
    draw.text(
        (col_x + 26 - lox, stat_y + stat_h - 32 - loy),
        "Оценок".upper(),
        fill=MUTED_COLOR,
        font=f_lbl,
    )

    # Right stat pill: Avg score + / 25
    rx1 = col_x + stat_w + stat_gap
    _draw_street_pill(
        draw,
        (rx1, stat_y, rx1 + stat_w, stat_y + stat_h),
        fill=palette.accent,
        outline=INK_COLOR,
        border_width=3,
        shadow_offset=(4, 4),
        radius=24,
    )
    avg_str = f"{avg_score:.2f}"
    ab = draw.textbbox((0, 0), avg_str, font=f_stat, anchor="ls")
    slb = draw.textbbox((0, 0), "/ 25", font=f_slash, anchor="ls")
    avg_w = ab[2] - ab[0]
    draw.text(
        (rx1 + 26 - ab[0], baseline_y),
        avg_str,
        fill=palette.badge_ink,
        font=f_stat,
        anchor="ls",
    )
    draw.text(
        (rx1 + 26 + avg_w + 8 - slb[0], baseline_y),
        "/ 25",
        fill=palette.badge_ink,
        font=f_slash,
        anchor="ls",
    )
    _, _, alox, aloy = _text_size(draw, "Средний балл".upper(), f_lbl)
    draw.text(
        (rx1 + 26 - alox, stat_y + stat_h - 32 - aloy),
        "Средний балл".upper(),
        fill=palette.badge_ink,
        font=f_lbl,
    )

    # 5. Footer row
    _draw_footer(
        draw,
        col_x,
        col_right,
        footer_y,
        f"Паспорт критика // {theme_label}",
        accent=LIME_COLOR,
    )

    buf = BytesIO()
    canvas.convert("RGB").save(buf, format="PNG", optimize=True)
    return buf.getvalue()


def render_site_og(
    title: str | None = None,
    subtitle: str | None = None,
    badge_text: str | None = None,
) -> bytes:
    """Render a 1200x630 branded OG card PNG for the main site or category/subcategory pages."""
    if not title and not subtitle and not badge_text:
        static_site_og = Path(__file__).resolve().parent.parent / "assets" / "og-site.png"
        if static_site_og.is_file():
            return static_site_og.read_bytes()

    _, palette = _get_palette("default")
    canvas = _create_paper_canvas()
    _draw_zine_deck(canvas, palette, "RATE EVERYTHING // KOCKERS")

    _paste_sticker_poster(
        canvas,
        None,
        box=(78, 83, 388, 533),
        radius=22,
        fallback_title="1—25",
        fallback_sub="6 RANKS // 7 CRITERIA",
    )

    draw = ImageDraw.Draw(canvas)
    col_x = 426
    col_right = 1054
    col_w = col_right - col_x

    # 1. Top die-cut badge
    f_badge = _load_font(15, "mono")
    resolved_badge = strip_markdown(badge_text) or (
        "KOCKERS // Каталог" if title else "KOCKERS // Шкала 25.00"
    )
    badge_box = _draw_diecut_pill(
        draw, col_x, 76, resolved_badge.upper(), f_badge, fill=LIME_COLOR, pad_x=16, pad_y=7
    )

    # 2. Title + signature dual underline
    resolved_title = strip_markdown(title) or "KOCKERS RATINGS"
    title_y = badge_box[3] + 18
    title_lines, f_title = _fit_title_lines(draw, resolved_title, col_w)
    last_line_w = 220
    cur_y = title_y
    line_gap = 6
    for ln in title_lines:
        lw, lh, lox, loy = _text_size(draw, ln, f_title)
        draw.text((col_x - lox, cur_y - loy), ln, fill=INK_COLOR, font=f_title)
        last_line_w = lw
        cur_y += lh + line_gap

    underline_bottom = _draw_graffiti_underline(
        canvas,
        col_x,
        cur_y - line_gap + 8,
        width=last_line_w,
        primary_color=LIME_COLOR,
        secondary_color=COBALT_COLOR,
    )
    draw = ImageDraw.Draw(canvas)

    # 3. Scale pill + optional subtitle or rank strip
    cursor_y = underline_bottom + 18
    f_scale = _load_font(34, "display")
    f_unit = _load_font(18, "mono")
    scale_str = "1.00 — 25.00"
    unit_str = "Шкала".upper()
    sb = draw.textbbox((0, 0), scale_str, font=f_scale, anchor="ls")
    ub = draw.textbbox((0, 0), unit_str, font=f_unit, anchor="ls")
    scale_w = sb[2] - sb[0]
    unit_w = ub[2] - ub[0]
    pad_x = 24
    pill_h = 62
    scale_pill_w = pad_x * 2 + scale_w + 12 + unit_w
    _draw_street_pill(
        draw,
        (col_x, cursor_y, col_x + scale_pill_w, cursor_y + pill_h),
        fill=LIME_COLOR,
        outline=INK_COLOR,
        border_width=3,
        shadow_offset=(4, 4),
    )
    ascent = max(-sb[1], -ub[1])
    descent = max(sb[3], ub[3], 0)
    baseline_y = cursor_y + (pill_h + ascent - descent) // 2
    draw.text(
        (col_x + pad_x - sb[0], baseline_y),
        scale_str,
        fill=INK_COLOR,
        font=f_scale,
        anchor="ls",
    )
    draw.text(
        (col_x + pad_x + scale_w + 12 - ub[0], baseline_y),
        unit_str,
        fill=INK_COLOR,
        font=f_unit,
        anchor="ls",
    )

    cursor_y += pill_h + 18

    # 4. Subtitle quote card OR 6-rank badge row
    footer_y = 506
    clean_sub = strip_markdown(subtitle)
    if clean_sub:
        avail_h = footer_y - cursor_y - 14
        if avail_h >= 54:
            max_lines = 2 if avail_h >= 96 else 1
            _draw_quote_card(
                draw,
                col_x,
                cursor_y,
                col_w,
                clean_sub,
                _load_font(19, "regular"),
                max_lines=max_lines,
            )
    else:
        f_rank = _load_font(14, "mono")
        ranks = ("DIRT", "BRONZE", "SILVER", "GOLD", "PLATINUM", "DIAMOND")
        rx = col_x
        ry = cursor_y + 4
        r_pad_x = 13
        r_h = 34
        r_gap = 8
        for rk in ranks:
            r_pal = TIER_PALETTES[rk.lower()]
            rw, rh, rox, roy = _text_size(draw, rk, f_rank)
            pw = rw + r_pad_x * 2
            if rx + pw > col_right and rx > col_x:
                rx = col_x
                ry += r_h + 10
            if ry + r_h <= footer_y - 12:
                _draw_street_pill(
                    draw,
                    (rx, ry, rx + pw, ry + r_h),
                    fill=r_pal.accent,
                    outline=INK_COLOR,
                    border_width=2,
                    shadow_offset=(3, 3),
                )
                draw.text(
                    (rx + r_pad_x - rox, ry + (r_h - rh) // 2 - roy),
                    rk,
                    fill=r_pal.badge_ink,
                    font=f_rank,
                )
                rx += pw + r_gap

    # 5. Footer row
    _draw_footer(
        draw,
        col_x,
        col_right,
        footer_y,
        "RATE EVERYTHING // 7 CRITERIA",
        accent=LIME_COLOR,
    )

    buf = BytesIO()
    canvas.convert("RGB").save(buf, format="PNG", optimize=True)
    return buf.getvalue()


def render_collection_og(
    title: str,
    username: str,
    items_count: int,
    kind: str = "list",
    description: str | None = None,
    cover_rel_path: str | None = None,
) -> bytes:
    """Render a 1200x630 OG card PNG for a public collection or tierlist."""
    is_tierlist = (kind or "").strip().lower() == "tierlist"
    kind_label = "TIERLIST" if is_tierlist else "COLLECTION"
    _, palette = _get_palette("gold" if is_tierlist else "diamond")
    canvas = _create_paper_canvas()
    _draw_zine_deck(canvas, palette, f"{kind_label} // KOCKERS")

    _paste_sticker_poster(
        canvas,
        cover_rel_path,
        box=(78, 83, 388, 533),
        radius=22,
        fallback_title="LIST",
        fallback_sub=f"{kind_label} // ZINE",
    )

    draw = ImageDraw.Draw(canvas)
    col_x = 426
    col_right = 1054
    col_w = col_right - col_x

    # 1. Top die-cut badge
    f_badge = _load_font(15, "mono")
    kind_ru = ("Тир-лист" if is_tierlist else "Подборка").upper()
    badge_box = _draw_diecut_pill(
        draw, col_x, 76, f"KOCKERS // {kind_ru}", f_badge, fill=LIME_COLOR, pad_x=16, pad_y=7
    )

    # 2. Collection title + dual graffiti underline
    title_y = badge_box[3] + 18
    title_lines, f_title = _fit_title_lines(draw, title, col_w)
    last_line_w = 180
    cur_y = title_y
    line_gap = 6
    for ln in title_lines:
        lw, lh, lox, loy = _text_size(draw, ln, f_title)
        draw.text((col_x - lox, cur_y - loy), ln, fill=INK_COLOR, font=f_title)
        last_line_w = lw
        cur_y += lh + line_gap

    underline_bottom = _draw_graffiti_underline(
        canvas,
        col_x,
        cur_y - line_gap + 8,
        width=last_line_w,
        primary_color=palette.accent,
        secondary_color=INK_COLOR,
    )
    draw = ImageDraw.Draw(canvas)

    # 3. Items count pill + kind pill
    pill_y = underline_bottom + 18
    f_count = _load_font(38, "display")
    f_lbl = _load_font(18, "mono")
    cnt_str = str(items_count)
    lbl_str = "Объектов".upper()
    cb = draw.textbbox((0, 0), cnt_str, font=f_count, anchor="ls")
    lb = draw.textbbox((0, 0), lbl_str, font=f_lbl, anchor="ls")
    cnt_w = cb[2] - cb[0]
    lbl_w = lb[2] - lb[0]
    pad_x = 22
    pill_h = 62
    cnt_pill_w = pad_x * 2 + cnt_w + 10 + lbl_w
    _draw_street_pill(
        draw,
        (col_x, pill_y, col_x + cnt_pill_w, pill_y + pill_h),
        fill=palette.accent,
        outline=INK_COLOR,
        border_width=3,
        shadow_offset=(4, 4),
    )
    ascent = max(-cb[1], -lb[1])
    descent = max(cb[3], lb[3], 0)
    baseline_y = pill_y + (pill_h + ascent - descent) // 2
    draw.text(
        (col_x + pad_x - cb[0], baseline_y),
        cnt_str,
        fill=palette.badge_ink,
        font=f_count,
        anchor="ls",
    )
    draw.text(
        (col_x + pad_x + cnt_w + 10 - lb[0], baseline_y),
        lbl_str,
        fill=palette.badge_ink,
        font=f_lbl,
        anchor="ls",
    )

    kind_x = col_x + cnt_pill_w + 16
    f_kind = _load_font(18, "mono")
    kw, kh, kox, koy = _text_size(draw, kind_ru, f_kind)
    kind_w = kw + 36
    kind_h = 50
    kind_y = pill_y + (pill_h - kind_h) // 2
    if kind_x + kind_w <= col_right:
        _draw_street_pill(
            draw,
            (kind_x, kind_y, kind_x + kind_w, kind_y + kind_h),
            fill=palette.soft,
            outline=INK_COLOR,
            border_width=3,
            shadow_offset=(4, 4),
        )
        draw.text(
            (kind_x + 18 - kox, kind_y + (kind_h - kh) // 2 - koy),
            kind_ru,
            fill=INK_COLOR,
            font=f_kind,
        )

    # 4. Optional description quote box
    footer_y = 506
    clean_desc = strip_markdown(description)
    if clean_desc:
        quote_y = pill_y + pill_h + 18
        avail_h = footer_y - quote_y - 14
        if avail_h >= 54:
            max_lines = 3 if avail_h >= 130 else (2 if avail_h >= 84 else 1)
            _draw_quote_card(
                draw,
                col_x,
                quote_y,
                col_w,
                clean_desc,
                _load_font(19, "regular"),
                max_lines=max_lines,
            )

    # 5. Footer row
    clean_user = strip_markdown(username) or "critic"
    _draw_footer(
        draw,
        col_x,
        col_right,
        footer_y,
        f"@{clean_user}",
        accent=LIME_COLOR,
    )

    buf = BytesIO()
    canvas.convert("RGB").save(buf, format="PNG", optimize=True)
    return buf.getvalue()
