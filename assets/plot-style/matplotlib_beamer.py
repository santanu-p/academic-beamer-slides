"""Matplotlib style for academic Beamer decks — import and call use_beamer_style().

Design rules enforced here (see references/03-plots-and-figures.md and
references/06-design-system-colors-fonts.md): vector PDF output, v1.8
white-background palettes (royal, plum, forest, coral), direct labels
preferred, y-axis grid only, no top/right spines, and colour+linestyle
encoding so series remain distinguishable in grayscale/CVD.
"""
from __future__ import annotations

import re
from pathlib import Path
import matplotlib as mpl
from cycler import cycler

NEUTRALS = {
    "alert": "#C81E1E",
    "muted": "#6E7280",
    "ink": "#181A1F",
    "paper": "#FFFFFF",
}

PALETTES = {
    "royal": {**NEUTRALS, "primary": "#1D4ED8", "accent": "#F59E0B", "boxfill": "#EFF6FF"},
    "plum": {**NEUTRALS, "primary": "#6D28D9", "accent": "#EAB308", "boxfill": "#F5F3FF"},
    "forest": {**NEUTRALS, "primary": "#166534", "accent": "#EA580C", "boxfill": "#F0FDF4"},
    "coral": {**NEUTRALS, "primary": "#0E7C7B", "accent": "#FF5A5F", "boxfill": "#F0FDFA"},
}

PALETTE = PALETTES["royal"]
MARKERS = ["o", "s", "^", "D"]
LINESTYLES = ["-", "--", ":", "-."]


def load_deck_palette(config_path: str | Path | None = None) -> str:
    """Read palette name from DECK_CONFIG.yaml (cwd or parent) if present, else 'royal'."""
    candidates = [Path(config_path)] if config_path else [Path("DECK_CONFIG.yaml"), Path("../DECK_CONFIG.yaml")]
    for p in candidates:
        if p.is_file():
            m = re.search(r'^palette:\s*["\']?([a-zA-Z0-9_-]+)["\']?', p.read_text(encoding="utf-8", errors="replace"), re.M)
            if m and m.group(1).lower() in PALETTES:
                return m.group(1).lower()
    return "royal"


def get_series(palette_name: str = "royal") -> list[str]:
    """High-contrast colour-blind-safer series order on white Paper."""
    pal = PALETTES.get(palette_name, PALETTES["royal"])
    # Keep Ink/Alert/Muted ahead of low-contrast yellow/amber Accent for thin lines
    return [pal["primary"], pal["ink"], pal["alert"], pal["muted"]]


def use_beamer_style(
    palette: str | None = None,
    font_size: int = 13,
    font_family: str = "Fira Sans",
) -> dict[str, str]:
    """Configure Matplotlib rcParams to match the deck palette and return it."""
    name = (palette or load_deck_palette()).lower()
    pal = PALETTES.get(name, PALETTES["royal"])
    series = get_series(name)
    mpl.rcParams.update({
        "figure.facecolor": pal["paper"],
        "axes.facecolor": pal["paper"],
        "axes.edgecolor": pal["ink"],
        "axes.labelcolor": pal["ink"],
        "axes.grid": True,
        "axes.grid.axis": "y",
        "grid.color": pal["muted"],
        "grid.alpha": 0.25,
        "grid.linewidth": 0.6,
        "axes.axisbelow": True,
        "xtick.color": pal["ink"],
        "ytick.color": pal["ink"],
        "text.color": pal["ink"],
        "font.family": "sans-serif",
        "font.sans-serif": [font_family, "DejaVu Sans", "Liberation Sans", "Arial"],
        "font.size": font_size,
        "axes.titlesize": font_size + 1,
        "axes.labelsize": font_size,
        "legend.frameon": False,
        "legend.fontsize": font_size - 2,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "savefig.bbox": "tight",
        "savefig.dpi": 300,
        "pdf.fonttype": 42,  # embed TrueType so deck fonts survive
    })
    mpl.rcParams["axes.prop_cycle"] = cycler(color=series) + cycler(linestyle=LINESTYLES)
    return pal


if __name__ == "__main__":
    print("Import this module and call use_beamer_style(palette='royal'); save figures as PDF.")
