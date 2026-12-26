"""Contrast maths for WCAG 2.2, used to validate tenant themes before they can go live."""

import re

from django.utils.translation import gettext as _

LIGHT_CANVAS = "#F8F9FC"
LIGHT_SURFACE = "#FFFFFF"
DARK_CANVAS = "#0F1829"
DARK_SURFACE = "#17243A"
BRAND_ACCENT = "#7775D8"
WHITE = "#FFFFFF"

TEXT_RATIO = 4.5
GRAPHIC_RATIO = 3.0

_HEX = re.compile(r"#[0-9A-Fa-f]{6}")


def normalize(value):
    value = str(value).strip()
    if not _HEX.fullmatch(value):
        raise ValueError(_("Use a six-digit colour such as #7775D8."))
    return value.upper()


def _rgb(value):
    return tuple(int(value[i : i + 2], 16) for i in (1, 3, 5))


def _luminance(value):
    channels = []
    for channel in _rgb(value):
        c = channel / 255
        channels.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2]


def contrast(first, second):
    high, low = sorted((_luminance(first), _luminance(second)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def mix(color, target, amount):
    pairs = zip(_rgb(color), _rgb(target), strict=True)
    return "#" + "".join(f"{round(a + (b - a) * amount):02X}" for a, b in pairs)


def adjust(color, backgrounds, ratio, target):
    """Move `color` towards `target` in small steps until it passes on every background."""
    for step in range(101):
        candidate = mix(color, target, step / 100)
        if all(contrast(candidate, background) >= ratio for background in backgrounds):
            return candidate
    return target


def accent_tokens(accent):
    """Derive the accessible accent roles. Raw brand colour is never used behind text."""
    accent = normalize(accent)
    soft_light = mix(accent, WHITE, 0.88)
    soft_dark = mix(accent, DARK_SURFACE, 0.78)
    return {
        "accent": accent,
        "strong_light": adjust(accent, [WHITE, LIGHT_CANVAS, soft_light], TEXT_RATIO, "#000000"),
        "strong_dark": adjust(accent, [DARK_CANVAS, DARK_SURFACE, soft_dark], TEXT_RATIO, WHITE),
        "soft_light": soft_light,
        "soft_dark": soft_dark,
    }


def audit(accent):
    accent = normalize(accent)
    tokens = accent_tokens(accent)
    pairs = [
        ("Accent graphic on light canvas", accent, LIGHT_CANVAS, GRAPHIC_RATIO),
        ("Accent graphic on dark canvas", accent, DARK_CANVAS, GRAPHIC_RATIO),
        ("White label on primary button", WHITE, tokens["strong_light"], TEXT_RATIO),
        ("Accent text on light canvas", tokens["strong_light"], LIGHT_CANVAS, TEXT_RATIO),
        ("Accent text on soft accent", tokens["strong_light"], tokens["soft_light"], TEXT_RATIO),
        ("Accent text on dark surface", tokens["strong_dark"], DARK_SURFACE, TEXT_RATIO),
        ("Accent text on soft dark accent", tokens["strong_dark"], tokens["soft_dark"], TEXT_RATIO),
    ]
    checks = [
        {
            "name": name,
            "foreground": front,
            "background": back,
            "ratio": round(contrast(front, back), 2),
            "required": required,
            "passed": contrast(front, back) >= required,
        }
        for name, front, back, required in pairs
    ]
    return {"accent": accent, "passed": all(c["passed"] for c in checks), "checks": checks}


def suggest(accent):
    """Nearest accent that works as a graphic on both the light and dark canvas."""
    accent = normalize(accent)
    if audit(accent)["passed"]:
        return accent
    darker = adjust(accent, [LIGHT_CANVAS], GRAPHIC_RATIO, "#000000")
    if audit(darker)["passed"]:
        return darker
    lighter = adjust(accent, [DARK_CANVAS], GRAPHIC_RATIO, WHITE)
    return lighter if audit(lighter)["passed"] else BRAND_ACCENT
