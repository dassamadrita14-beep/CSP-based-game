"""Character, item, and location artwork for the Streamlit game."""

import base64
import os
from functools import lru_cache

from game_data import BAGS, LOCATIONS, MOTIVES

CHAR = {
    "Alice": {
        "skin": "#f1c27d",
        "hair": "#5a3825",
        "style": "long",
        "shirt": "#8e44ad",
        "extra": "glasses",
        "role": "Retired professor",
        "bio": "Razor-sharp memory and a calm smile. Nothing escapes her notice.",
    },
    "Bob": {
        "skin": "#c68642",
        "hair": "#1f1f1f",
        "style": "short",
        "shirt": "#2e86c1",
        "extra": "mustache",
        "role": "Art dealer",
        "bio": "Charming and well-connected, and he always knows a little too much.",
    },
    "Carol": {
        "skin": "#ffdbac",
        "hair": "#d9a520",
        "style": "long",
        "shirt": "#c0392b",
        "extra": "earrings",
        "role": "Family lawyer",
        "bio": "Polite, precise and impossible to read. She guards many secrets.",
    },
    "David": {
        "skin": "#8d5524",
        "hair": "#111111",
        "style": "short",
        "shirt": "#27ae60",
        "extra": "tie",
        "role": "Head butler",
        "bio": "Has served Blackwood Manor for twenty years. Nervous tonight.",
    },
    "Eve": {
        "skin": "#e0ac69",
        "hair": "#a8321e",
        "style": "long",
        "shirt": "#f39c12",
        "extra": "beret",
        "role": "Young journalist",
        "bio": "Ambitious and curious. Invited to write a story about the manor.",
    },
}

LOC_EMOJI = {
    "Library": "📚",
    "Garden": "🌳",
    "Kitchen": "🍳",
    "Ballroom": "💃",
    "Secret Room": "🗝️",
}
LOC_COLORS = {
    "Library": ("#8d6e63", "#3e2723"),
    "Garden": ("#43a047", "#1b5e20"),
    "Kitchen": ("#fb8c00", "#bf360c"),
    "Ballroom": ("#ab47bc", "#4a148c"),
    "Secret Room": ("#607d8b", "#1c2833"),
}
MOT_EMOJI = {
    "Revenge": "🔥",
    "Greed": "💰",
    "Jealousy": "💚",
    "Blackmail": "✉️",
    "Power": "👑",
}
BAG_HEX = {
    "red": "#e74c3c",
    "blue": "#3498db",
    "green": "#2ecc71",
    "black": "#1c1c1c",
    "yellow": "#f1c40f",
}

IMG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "images")


def svg_uri(svg):
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


@lru_cache(maxsize=None)
def user_image_uri(key):
    for extension, mime in (
        ("png", "png"),
        ("jpg", "jpeg"),
        ("jpeg", "jpeg"),
        ("webp", "webp"),
    ):
        path = os.path.join(IMG_DIR, f"{key}.{extension}")
        if os.path.exists(path):
            with open(path, "rb") as image_file:
                encoded = base64.b64encode(image_file.read()).decode()
            return f"data:image/{mime};base64,{encoded}"
    return None


def slug(text):
    return text.lower().replace(" ", "_")


@lru_cache(maxsize=None)
def avatar_svg(name):
    character = CHAR[name]
    skin, hair, shirt = (
        character["skin"],
        character["hair"],
        character["shirt"],
    )
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200">',
        '<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#4a4e73"/><stop offset="1" stop-color="#1b1d2e"/>'
        "</linearGradient></defs>",
        '<rect width="200" height="200" rx="28" fill="url(#g)"/>',
    ]
    if character["style"] == "long":
        parts.append(
            f'<path d="M50 92 Q48 28 100 28 Q152 28 150 92 L156 165 L44 165 Z" '
            f'fill="{hair}"/>'
        )
    parts.extend(
        [
            f'<path d="M25 200 Q28 142 100 136 Q172 142 175 200 Z" fill="{shirt}"/>',
            f'<rect x="88" y="112" width="24" height="30" rx="8" fill="{skin}"/>',
            '<path d="M88 130 Q100 140 112 130" fill="rgba(0,0,0,.15)"/>',
            f'<ellipse cx="100" cy="90" rx="40" ry="46" fill="{skin}"/>',
            f'<path d="M58 90 Q54 36 100 36 Q146 36 142 90 Q128 62 100 62 '
            f'Q72 62 58 90 Z" fill="{hair}"/>',
            '<circle cx="84" cy="92" r="4.5" fill="#222"/>'
            '<circle cx="116" cy="92" r="4.5" fill="#222"/>',
            '<path d="M74 82 Q84 77 94 82 M106 82 Q116 77 126 82" '
            'stroke="#222" stroke-width="3" fill="none" stroke-linecap="round"/>',
            '<path d="M100 96 L96 108 L104 108" stroke="rgba(0,0,0,.25)" '
            'stroke-width="2.5" fill="none" stroke-linejoin="round"/>',
            '<path d="M86 118 Q100 128 114 118" stroke="#7a2e2e" '
            'stroke-width="3.5" fill="none" stroke-linecap="round"/>',
        ]
    )

    extra = character["extra"]
    if extra == "glasses":
        parts.append(
            '<circle cx="84" cy="92" r="13" stroke="#222" stroke-width="3" '
            'fill="rgba(255,255,255,.12)"/>'
            '<circle cx="116" cy="92" r="13" stroke="#222" stroke-width="3" '
            'fill="rgba(255,255,255,.12)"/>'
            '<line x1="97" y1="92" x2="103" y2="92" stroke="#222" stroke-width="3"/>'
        )
    elif extra == "mustache":
        parts.append(
            f'<path d="M80 110 Q100 100 120 110 Q100 116 80 110 Z" fill="{hair}"/>'
        )
    elif extra == "earrings":
        parts.append(
            '<circle cx="60" cy="108" r="5" fill="#ffd700"/>'
            '<circle cx="140" cy="108" r="5" fill="#ffd700"/>'
        )
    elif extra == "tie":
        parts.append(
            '<polygon points="100,138 92,146 96,152 94,184 100,192 106,184 '
            '104,152 108,146" fill="#7b241c"/>'
        )
    elif extra == "beret":
        parts.append(
            '<path d="M52 64 Q100 8 148 64 Q100 50 52 64 Z" fill="#c0392b"/>'
            '<circle cx="100" cy="22" r="6" fill="#c0392b"/>'
        )
    parts.append("</svg>")
    return "".join(parts)


@lru_cache(maxsize=None)
def bag_svg(color):
    hex_color = BAG_HEX[color]
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
        '<path d="M22 24 Q22 7 32 7 Q42 7 42 24" fill="none" stroke="#ddd" '
        'stroke-width="4" stroke-linecap="round"/>'
        f'<rect x="10" y="22" width="44" height="34" rx="8" fill="{hex_color}" '
        'stroke="rgba(255,255,255,.65)" stroke-width="2"/>'
        '<rect x="26" y="34" width="12" height="8" rx="2" '
        'fill="rgba(255,255,255,.35)"/></svg>'
    )


def char_img(name, size, gray=False, border=None):
    uri = user_image_uri(slug(name)) or svg_uri(avatar_svg(name))
    style = f"width:{size}px;height:{size}px;object-fit:cover;border-radius:22px;"
    if gray:
        style += "filter:grayscale(1);opacity:.3;"
    if border:
        style += f"border:4px solid {border};"
    return f'<img src="{uri}" alt="{name} portrait" style="{style}">'


def bag_img(color, size=22):
    uri = user_image_uri(f"{color}_bag") or svg_uri(bag_svg(color))
    return (
        f'<img src="{uri}" alt="{color} bag" title="{color} bag" '
        f'style="width:{size}px;height:{size}px;vertical-align:middle;">'
    )


def loc_tile(location, width=150, height=100):
    uri = user_image_uri(slug(location))
    if uri:
        return (
            f'<div class="loc" style="width:{width}px;height:{height}px;'
            f'background:url({uri}) center/cover;">'
            f'<span class="loc-label">{location}</span></div>'
        )
    color1, color2 = LOC_COLORS[location]
    return (
        f'<div class="loc" style="width:{width}px;height:{height}px;'
        f'background:linear-gradient(135deg,{color1},{color2});">'
        f'<span class="loc-emoji" style="font-size:{int(height * 0.5)}px">'
        f"{LOC_EMOJI[location]}</span>"
        f'<span class="loc-label">{location}</span></div>'
    )


def legend_html():
    locations = "".join(
        f'<span class="tag">{LOC_EMOJI[location]} {location}</span>'
        for location in LOCATIONS
    )
    motives = "".join(
        f'<span class="tag">{MOT_EMOJI[motive]} {motive}</span>'
        for motive in MOTIVES
    )
    bags = "".join(
        f'<span class="tag">{bag_img(bag, 18)} {bag.title()}</span>'
        for bag in BAGS
    )
    return (
        f'<div class="legend"><b>📍 Locations</b><br>{locations}<br>'
        f'<b>🎭 Motives</b><br>{motives}<br><b>👜 Bags</b><br>{bags}</div>'
    )
