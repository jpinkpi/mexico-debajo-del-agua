
import os
from glob import glob

import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator

from src.visual_theme import (
    PALETA_MDA as P,
    apply_mda_theme,
    add_umbral_signature
)  
# 1. Cargar datos macroeconómicos

df = pd.read_csv(
    "data/processed/mexico_macro_anual_1994_2025.csv"
)

df = df.sort_values("anio").reset_index(drop=True)

# 2. Normalizar nombres de las variables

df = df.rename(columns={
    "pib_real_var_pct": "crecimiento_pib_real_pct",
    "pib_pc_usd_constantes_2015": "pib_per_capita_usd_2015",
    "inflacion_consumidor_pct": "inflacion_ipc_pct",
    "tipo_cambio_prom_mxn_usd": "tipo_cambio_mxn_por_usd"
})

df = df.sort_values("anio")

print(df.head())
print(df.isna().sum())


# 3. Configuración visual

apply_mda_theme()

fig, axes = plt.subplots(
    3, 2,
    figsize=(16, 12),
    sharex=True
)

axes = axes.flatten()

indicators = [
    ("crecimiento_pib_real_pct",
     "Crecimiento del PIB real", "% anual", "bar"),

    ("pib_per_capita_usd_2015",
     "PIB real per cápita", "USD constantes de 2015", "line"),

    ("inflacion_ipc_pct",
     "Inflación al consumidor", "% anual", "line"),

    ("desempleo_oit_pct",
     "Tasa de desempleo", "% de la fuerza laboral", "line"),

    ("tipo_cambio_mxn_por_usd",
     "Tipo de cambio promedio", "MXN/USD", "line"),

    ("saldo_bienes_servicios_pct_pib",
     "Saldo de bienes y servicios", "% del PIB", "bar")
]


# 4. Construcción de los gráficos

for ax, (column, title, unit, chart_type) in zip(
    axes, indicators
):

    if chart_type == "bar":

        colors = [
    P["primary"] if value >= 0 else P["negative"]
    for value in df[column]
]
        ax.bar(
            df["anio"],
            df[column],
            color=colors,
            width=0.75
        )

        ax.axhline(0, color="black", linewidth=0.8)

    else:

        ax.plot(
            df["anio"],
            df[column],
            color=P["primary"],
            linewidth=2,
            marker="o",
            markersize=3
        )

    ax.set_title(title, loc="left", fontweight="bold")
    ax.set_ylabel(unit)

    ax.xaxis.set_major_locator(MultipleLocator(5))

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    ax.grid(axis="y", alpha=0.25)
    ax.grid(axis="x", visible=False)


# 5. Títulos y fuente

fig.suptitle(
    "MÉXICO DEBAJO DEL AGUA",
    fontsize=24,
    fontweight="bold",
    y=0.97
)

fig.text(
    0.5, 0.92,
    f"Evolución macroeconómica | "
    f"{df['anio'].min()}–{df['anio'].max()}",
    ha="center",
    fontsize=14,
    color=P["muted"]
)

fig.text(
    0.07, 0.025,
    "Fuente: Banco Mundial | World Development Indicators",
    fontsize=10,
    color=P["muted"]
)

fig.subplots_adjust(
    left=0.08,
    right=0.97,
    top=0.86,
    bottom=0.08,
    hspace=0.35,
    wspace=0.25
)



# 6. Exportar visualización

os.makedirs("outputs/figures", exist_ok=True)
add_umbral_signature(fig, "MDA-01")
fig.savefig(
    "outputs/figures/macro_wdi_dashboard.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()
