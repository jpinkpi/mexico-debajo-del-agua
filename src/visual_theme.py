"""UMBRAL | Sonora Nocturna: identidad visual para Matplotlib."""
from contextlib import contextmanager

import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, to_rgb
from cycler import cycler

PALETA_MDA = {
    "background": "#161B18",
    "surface": "#202922",
    "grid": "#34463B",
    "deep_green": "#466354",
    "production": "#678675",
    "primary": "#9BA68D",
    "secondary": "#BD8963",
    "accent": "#E5DDCD",
    "negative": "#D47764",
    "text": "#E5DDCD",
    "muted": "#9BA68D",
    "export": "#BD8963",
    "import": "#9BA68D",
}
P = PALETA_MDA

MDA_RC = {
    "font.family": "DejaVu Sans",
    "font.size": 11,
    "figure.facecolor": P["background"],
    "axes.facecolor": P["background"],
    "axes.edgecolor": P["grid"],
    "axes.labelcolor": P["text"],
    "axes.titlecolor": P["text"],
    "axes.titleweight": "bold",
    "text.color": P["text"],
    "xtick.color": P["muted"],
    "ytick.color": P["muted"],
    "grid.color": P["grid"],
    "grid.alpha": 0.65,
    "grid.linewidth": 0.7,
    "axes.axisbelow": True,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.prop_cycle": cycler(color=[P[k] for k in ("primary", "secondary", "production", "accent", "negative")]),
    "legend.frameon": False,
    "legend.labelcolor": P["text"],
    "savefig.facecolor": "auto",
    "savefig.edgecolor": "auto",
    "savefig.dpi": 300,
}


def apply_mda_theme():
    """Aplicar el tema a las siguientes figuras del script."""
    plt.rcParams.update(MDA_RC)


@contextmanager
def mda_theme():
    """Aplicar el tema temporalmente sin alterar otras figuras."""
    with plt.rc_context(MDA_RC):
        yield


def add_umbral_signature(fig, code, y=0.025):
    fig.text(0.96, y, f"UMBRAL / {code}", ha="right", va="baseline",
             fontfamily="DejaVu Sans Mono", fontsize=9, color=P["secondary"])


def correlation_cmap():
    return LinearSegmentedColormap.from_list(
        "umbral_correlation", [P["negative"], P["surface"], P["primary"]]
    )


def contrast_text(color):
    """Elegir texto claro u oscuro según el contraste con el fondo."""
    def luminance(c):
        rgb = to_rgb(c)
        lin = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in rgb]
        return sum(v * w for v, w in zip(lin, (0.2126, 0.7152, 0.0722)))
    bg = luminance(color)
    def ratio(c):
        fg = luminance(c)
        return (max(bg, fg) + 0.05) / (min(bg, fg) + 0.05)
    return max((P["text"], P["background"]), key=ratio)