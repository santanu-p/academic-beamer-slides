"""Matplotlib style for academic Beamer decks — import and call use_beamer_style().

Design rules enforced here (see references/03-plots-and-figures.md):
vector PDF output, deck palette, direct labels preferred, no chartjunk,
no top/right spines, honest axes. Replace the palette hexes with your deck's.
"""
import matplotlib as mpl

PALETTE = {
    "primary": "#0F2A44",
    "accent": "#C9A227",
    "alert": "#B94A48",
    "muted": "#7A8699",
    "ink": "#1E2430",
    "paper": "#FAF7F0",
    "boxfill": "#EEF1F5",
}
# Colour-blind-safer series order: pair colour with marker/linestyle too.
SERIES = ["#0F2A44", "#C9A227", "#0D9488", "#B94A48", "#7A8699"]


def use_beamer_style(font_size: int = 13) -> None:
    mpl.rcParams.update({
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "axes.edgecolor": PALETTE["ink"],
        "axes.labelcolor": PALETTE["ink"],
        "axes.grid": True,
        "grid.color": PALETTE["muted"],
        "grid.alpha": 0.25,
        "grid.linewidth": 0.6,
        "axes.axisbelow": True,
        "xtick.color": PALETTE["ink"],
        "ytick.color": PALETTE["ink"],
        "text.color": PALETTE["ink"],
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
    mpl.rcParams["axes.prop_cycle"] = mpl.cycler(color=SERIES)


if __name__ == "__main__":
    print("Import this module and call use_beamer_style(); save figures as PDF.")
