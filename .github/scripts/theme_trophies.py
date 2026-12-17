#!/usr/bin/env python3
"""Apply the monochrome-and-crimson Knight theme to github-profile-trophy SVGs."""

from __future__ import annotations

import re
import sys
from pathlib import Path

CARD_RE = re.compile(
    r'(<svg\s+x="[^"]+"\s+y="[^"]+"\s+width="110"\s+height="110".*?)(?=<svg\s+x="[^"]+"\s+y="[^"]+"\s+width="110"|</svg>\s*\Z)',
    re.DOTALL,
)

RANK_PALETTES = {
    "SECRET": {
        "stops": ("#ff2e4c", "#d70c2a", "#690b1c"),
        "border": "#7a1021",
        "circle": "#d70c2a",
        "rank_text": "#ffffff",
        "pts": "#ff5c72",
        "bar": "#d70c2a",
    },
    "S": {
        "stops": ("#ff2e4c", "#d70c2a", "#690b1c"),
        "border": "#7a1021",
        "circle": "#d70c2a",
        "rank_text": "#ffffff",
        "pts": "#ff5c72",
        "bar": "#d70c2a",
    },
    "AA": {
        "stops": ("#ffffff", "#c4c4d0", "#6e6e7a"),
        "border": "#3a3a46",
        "circle": "#9a081d",
        "rank_text": "#ffffff",
        "pts": "#d4d4dc",
        "bar": "#d70c2a",
    },
    "A": {
        "stops": ("#ffffff", "#c4c4d0", "#6e6e7a"),
        "border": "#3a3a46",
        "circle": "#9a081d",
        "rank_text": "#ffffff",
        "pts": "#d4d4dc",
        "bar": "#d70c2a",
    },
    "B": {
        "stops": ("#b8b8c4", "#7e7e8c", "#44444e"),
        "border": "#26262e",
        "circle": "#d4d4dc",
        "rank_text": "#0b0b0f",
        "pts": "#9a9aa6",
        "bar": "#9a9aa6",
    },
    "C": {
        "stops": ("#7e7e8a", "#52525e", "#2d2d36"),
        "border": "#22222a",
        "circle": "#26262e",
        "rank_text": "#b4b4c0",
        "pts": "#82828e",
        "bar": "#6e6e7a",
    },
    "?": {
        "stops": ("#5c5c66", "#3d3d46", "#222229"),
        "border": "#1d1d24",
        "circle": "#1f1f26",
        "rank_text": "#7e7e8a",
        "pts": "#6e6e78",
        "bar": "#4a4a54",
    },
}


def style_card(card: str) -> str:
    grad_match = re.search(r'<linearGradient\s+id="([^"]+)"', card)
    rank_match = re.search(r'<text\s+x="6"\s+y="8"[^>]*>([^<]+)<', card)
    grad_id = grad_match.group(1) if grad_match else "?"
    rank_char = rank_match.group(1).strip() if rank_match else grad_id
    palette = RANK_PALETTES.get(grad_id) or RANK_PALETTES.get(rank_char) or RANK_PALETTES["?"]

    # Style outer card background & hairline border
    card = re.sub(
        r'(<rect\s+x="0\.5"\s+y="0\.5"[^>]*?)stroke="[^"]*"\s+fill="[^"]*"\s+stroke-opacity="[^"]*"\s+fill-opacity="[^"]*"',
        rf'\g<1>stroke="{palette["border"]}" fill="#0b0b0f" stroke-opacity="1" fill-opacity="1"',
        card,
        count=1,
    )

    # Style 3-stop cup gradient
    stops = palette["stops"]
    stop_idx = 0

    def replace_stop(match: re.Match[str]) -> str:
        nonlocal stop_idx
        color = stops[min(stop_idx, len(stops) - 1)]
        stop_idx += 1
        return f'{match.group(1)}stop-color="{color}"'

    card = re.sub(r'(<stop\s+offset="[^"]+"\s+)stop-color="[^"]*"', replace_stop, card)

    # Style optional background mini-trophy for AA/AAA cards
    card = re.sub(
        r'(<svg\s+x="68"\s+y="35"[^>]*?fill=")[^"]*"',
        r'\g<1>#690b1c"',
        card,
    )

    # Style rank badge circle and letter (all occurrences for AA/AAA dual-cup cards)
    card = re.sub(
        r'(<circle\s+cx="8"\s+cy="6"\s+r="4"\s+)fill="[^"]*"',
        rf'\g<1>fill="{palette["circle"]}"',
        card,
    )
    card = re.sub(
        r'(<text\s+x="6"\s+y="8"[^>]*?)fill="[^"]*"',
        rf'\g<1>fill="{palette["rank_text"]}"',
        card,
    )

    # Style title, subtitle, and points text
    card = re.sub(
        r'(<text\s+x="50%"\s+y="18"[^>]*?)fill="[^"]*"',
        r'\g<1>fill="#ffffff"',
        card,
        count=1,
    )
    card = re.sub(
        r'(<text\s+x="50%"\s+y="85"[^>]*?)fill="[^"]*"',
        r'\g<1>fill="#d4d4dc"',
        card,
        count=1,
    )
    card = re.sub(
        r'(<text\s+x="50%"\s+y="97"[^>]*?)fill="[^"]*"',
        rf'\g<1>fill="{palette["pts"]}"',
        card,
        count=1,
    )

    # Style progress bar track and fill
    card = re.sub(
        r'(<rect\s+x="15"\s+y="101"[^>]*?opacity=")[^"]*("\s+fill=")[^"]*"',
        r'\g<1>0.65\g<2>#26262e"',
        card,
        count=1,
    )
    card = re.sub(
        r'(id="[^"]*-rank-progress"[^>]*?fill=")[^"]*"',
        rf'\g<1>{palette["bar"]}"',
        card,
        count=1,
    )
    return card


def theme_svg(svg_text: str) -> str:
    stripped = svg_text.strip()
    if "<svg" not in stripped:
        raise ValueError("Input does not contain a valid <svg> root")
    return CARD_RE.sub(lambda m: style_card(m.group(1)), stripped) + "\n"


def main() -> int:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("trophies.svg")
    original = path.read_text(encoding="utf-8")
    themed = theme_svg(original)
    path.write_text(themed, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
