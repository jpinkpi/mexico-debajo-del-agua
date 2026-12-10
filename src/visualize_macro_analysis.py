
import os

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from matplotlib.ticker import MultipleLocator, ScalarFormatter

from src.visual_theme import (
    PALETA_MDA as P,
    apply_mda_theme,
    add_umbral_signature,
    correlation_cmap,
    contrast_text
)


# 1. Carga de resultados

df = pd.read_csv(
    "data/processed/macro_wdi_indicadores_derivados.csv"
)

corr = pd.read_csv(
    "outputs/tables/macro_wdi_correlaciones.csv",
    index_col=0
)

okun = pd.read_csv(
    "outputs/tables/macro_wdi_okun.csv"
)

df = df.sort_values("anio").reset_index(drop=True)


# 2. Configuración visual | UMBRAL

apply_mda_theme()

VERDE = P["production"]
ROJO = P["negative"]
AZUL = P["primary"]
DORADO = P["secondary"]
GRIS = P["muted"]

fig, axes = plt.subplots(
    2, 2,
    figsize=(18, 12)
)

ax1, ax2, ax3, ax4 = axes.flatten()


# 3. Índices macroeconómicos acumulados

series = [
    (
        "pib_pc_indice_1994",
        "PIB real per cápita",
        P["production"]
    ),
    (
        "ipc_indice_1994",
        "Nivel de precios",
        P["secondary"]
    ),
    (
        "tipo_cambio_indice_1994",
        "Tipo de cambio",
        P["primary"]
    )
]

for columna, etiqueta, color in series:

    ax1.plot(
        df["anio"],
        df[columna],
        color=color,
        linewidth=2.5,
        label=etiqueta
    )

    ultimo = df[columna].iloc[-1]

    ax1.annotate(
        f"{ultimo:.1f}",
        (df["anio"].iloc[-1], ultimo),
        xytext=(7, 0),
        textcoords="offset points",
        color=color,
        fontweight="bold"
    )

ax1.set_yscale("log")

ax1.set_yticks([100, 200, 500, 1000])

ax1.yaxis.set_major_formatter(
    ScalarFormatter()
)

ax1.axhline(
    100,
    color=P["muted"],
    linestyle="--",
    linewidth=1,
    alpha=0.65
)

ax1.set_title(
    "01 | Evolución macroeconómica acumulada",
    loc="left",
    fontweight="bold",
    color=P["text"],
    pad=15
)

ax1.set_ylabel(
    "Índice 1994 = 100 (escala log.)"
)

ax1.set_xlim(1993, 2029)

ax1.legend(
    frameon=False,
    labelcolor=P["text"]
)


# 4. Crecimiento económico y media móvil

colores = [
    VERDE if valor >= 0 else ROJO
    for valor in df["crecimiento_pib_real_pct"]
]

ax2.bar(
    df["anio"],
    df["crecimiento_pib_real_pct"],
    color=colores,
    alpha=0.85,
    label="Crecimiento anual",
    zorder=3
)

ax2.plot(
    df["anio"],
    df["pib_real_media_movil_5a_pct"],
    color=DORADO,
    linewidth=2.8,
    label="Media móvil de 5 años",
    zorder=4
)

crisis = {
    1995: "Crisis del peso",
    2009: "Crisis financiera",
    2020: "Pandemia"
}

for anio, nombre in crisis.items():

    ax2.axvspan(
        anio - 0.5,
        anio + 0.5,
        color=ROJO,
        alpha=0.10,
        zorder=1
    )

    valor = df.loc[
        df["anio"] == anio,
        "crecimiento_pib_real_pct"
    ].iloc[0]

    ax2.annotate(
        nombre,
        (anio, valor),
        xytext=(0, -15),
        textcoords="offset points",
        ha="center",
        fontsize=8,
        color=P["muted"]
    )

ax2.axhline(
    0,
    color=P["muted"],
    linewidth=0.8,
    alpha=0.75
)

ax2.set_title(
    "02 | Crecimiento y ciclo económico",
    loc="left",
    fontweight="bold",
    color=P["text"],
    pad=15
)

ax2.set_ylabel(
    "Crecimiento real anual (%)"
)

ax2.margins(y=0.18)

ax2.legend(
    frameon=False,
    labelcolor=P["text"]
)


# 5. Matriz de correlaciones de Pearson

nombres = {
    "crecimiento_pib_real_pct": "Crecimiento PIB",
    "crecimiento_pib_pc_pct": "Crecimiento PIB pc",
    "inflacion_ipc_pct": "Inflación",
    "variacion_desempleo_pp": "Δ Desempleo",
    "variacion_tipo_cambio_pct": "Δ Tipo de cambio",
    "saldo_bienes_servicios_pct_pib": "Saldo B/S"
}

corr = corr.rename(
    index=nombres,
    columns=nombres
)

imagen = ax3.imshow(
    corr,
    cmap=correlation_cmap(),
    vmin=-1,
    vmax=1,
    interpolation="nearest"
)

ax3.set_anchor("W")

ax3.set_xticks(
    range(len(corr.columns))
)

ax3.set_yticks(
    range(len(corr.index))
)

ax3.set_xticklabels(
    corr.columns,
    rotation=25,
    ha="right",
    fontsize=9,
    color=P["text"]
)

ax3.set_yticklabels(
    corr.index,
    fontsize=9,
    color=P["text"]
)


# Etiquetas numéricas con contraste automático

for i in range(len(corr.index)):

    for j in range(len(corr.columns)):

        valor = corr.iloc[i, j]

        color_celda = imagen.cmap(
            imagen.norm(valor)
        )

        ax3.text(
            j,
            i,
            f"{valor:.2f}",
            ha="center",
            va="center",
            color=contrast_text(color_celda),
            fontsize=10,
            fontweight="medium"
        )


# Separación visual entre celdas

ax3.set_xticks(
    np.arange(-0.5, len(corr.columns), 1),
    minor=True
)

ax3.set_yticks(
    np.arange(-0.5, len(corr.index), 1),
    minor=True
)

ax3.grid(False)

ax3.grid(
    which="minor",
    color=P["background"],
    linewidth=1.5
)

ax3.tick_params(
    which="minor",
    bottom=False,
    left=False
)

ax3.tick_params(
    which="major",
    length=0
)

for spine in ax3.spines.values():

    spine.set_visible(False)


# Escala cromática de correlaciones

cbar = fig.colorbar(
    imagen,
    ax=ax3,
    fraction=0.046,
    pad=0.04
)

cbar.set_ticks(
    [-1, -0.5, 0, 0.5, 1]
)

cbar.ax.tick_params(
    colors=P["muted"],
    labelsize=9,
    length=0
)

cbar.outline.set_edgecolor(
    P["grid"]
)

cbar.set_label(
    "Coeficiente de Pearson",
    fontsize=10,
    color=P["muted"],
    labelpad=12
)

ax3.set_title(
    "03 | Correlaciones de Pearson",
    loc="left",
    fontweight="bold",
    color=P["text"],
    pad=15
)


# 6. Regresión de Okun

muestra = df[
    [
        "anio",
        "crecimiento_pib_real_pct",
        "variacion_desempleo_pp"
    ]
].dropna().copy()

x = muestra["crecimiento_pib_real_pct"]
y = muestra["variacion_desempleo_pp"]

alfa = okun["intercepto"].iloc[0]
beta = okun["coeficiente_pib"].iloc[0]
r2 = okun["r2"].iloc[0]


# Observaciones anuales

ax4.scatter(
    x,
    y,
    color=P["primary"],
    alpha=0.85,
    s=55,
    edgecolors=P["background"],
    linewidths=0.5,
    label="Observaciones anuales",
    zorder=3
)


# Recta de regresión

x_linea = np.linspace(
    x.min(),
    x.max(),
    200
)

ax4.plot(
    x_linea,
    alfa + beta * x_linea,
    color=P["secondary"],
    linewidth=2.2,
    label="Regresión MCO",
    zorder=4
)


# Destacar observaciones influyentes

for anio in [1995, 1996, 2020]:

    punto = muestra.loc[
        muestra["anio"] == anio
    ]

    if punto.empty:
        continue

    gx = punto[
        "crecimiento_pib_real_pct"
    ].iloc[0]

    gy = punto[
        "variacion_desempleo_pp"
    ].iloc[0]

    estimado = alfa + beta * gx

    # Residuos

    ax4.vlines(
        gx,
        min(gy, estimado),
        max(gy, estimado),
        color=P["negative"],
        linestyle="--",
        linewidth=1.3,
        alpha=0.8,
        zorder=4
    )

    # Observaciones influyentes

    ax4.scatter(
        gx,
        gy,
        color=P["negative"],
        edgecolors=P["background"],
        linewidths=0.7,
        s=85,
        zorder=5
    )

    ax4.annotate(
        str(anio),
        (gx, gy),
        xytext=(7, 7),
        textcoords="offset points",
        fontsize=10,
        fontweight="bold",
        color=P["negative"]
    )


# Líneas de referencia

ax4.axhline(
    0,
    color=P["muted"],
    linewidth=0.8,
    linestyle="--",
    alpha=0.65
)

ax4.axvline(
    0,
    color=P["muted"],
    linewidth=0.8,
    linestyle="--",
    alpha=0.65
)


# Umbral de crecimiento estimado

if beta != 0:

    umbral = -alfa / beta

    ax4.scatter(
        umbral,
        0,
        color=P["accent"],
        edgecolors=P["background"],
        linewidths=0.8,
        s=90,
        marker="D",
        zorder=6,
        label=f"Umbral: {umbral:.2f}%"
    )


# Recuadro de resultados econométricos

texto = (
    f"Intercepto = {alfa:.4f}\n"
    f"Beta       = {beta:.4f}\n"
    f"R²         = {r2:.4f}\n"
    f"N          = {len(muestra)}"
)

ax4.text(
    0.97,
    0.97,
    texto,
    transform=ax4.transAxes,
    ha="right",
    va="top",
    fontsize=10,
    fontfamily="DejaVu Sans Mono",
    color=P["text"],
    bbox={
        "boxstyle": "square,pad=0.6",
        "facecolor": P["surface"],
        "edgecolor": P["grid"],
        "linewidth": 0.8,
        "alpha": 0.95
    }
)

ax4.set_title(
    "04 | Ley de Okun en México",
    loc="left",
    fontweight="bold",
    color=P["text"],
    pad=15
)

ax4.set_xlabel(
    "Crecimiento del PIB real (%)"
)

ax4.set_ylabel(
    "Variación del desempleo (pp)"
)

ax4.legend(
    loc="lower left",
    frameon=False,
    labelcolor=P["text"],
    fontsize=9
)


# 7. Ajustes generales

for ax in [ax1, ax2, ax4]:

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    ax.spines["bottom"].set_color(
        P["grid"]
    )

    ax.spines["left"].set_color(
        P["grid"]
    )

    ax.grid(
        axis="y",
        color=P["grid"],
        alpha=0.65,
        linewidth=0.7
    )

    ax.grid(
        axis="x",
        color=P["grid"],
        alpha=0.25,
        linewidth=0.6
    )

    ax.tick_params(
        axis="both",
        colors=P["muted"],
        length=3
    )

    ax.set_axisbelow(True)

for ax in [ax1, ax2]:

    ax.xaxis.set_major_locator(
        MultipleLocator(5)
    )


# 8. Identidad editorial | UMBRAL

fig.suptitle(
    "MÉXICO DEBAJO DEL AGUA",
    fontsize=26,
    fontweight="bold",
    color=P["text"],
    y=0.975
)

fig.text(
    0.5,
    0.925,
    "Análisis estadístico y económico | 1994–2025",
    ha="center",
    fontsize=14,
    color=P["muted"]
)


# Fuente de información

fig.text(
    0.07,
    0.025,
    "Fuente: Banco Mundial (WDI) | Elaboración propia",
    fontsize=9,
    color=P["muted"]
)


# Línea editorial inferior

fig.add_artist(
    plt.Line2D(
        [0.07, 0.96],
        [0.045, 0.045],
        transform=fig.transFigure,
        color=P["grid"],
        linewidth=0.8
    )
)


# Firma editorial

add_umbral_signature(
    fig,
    "MDA-02",
    y=0.025
)


# Distribución de los paneles
fig.subplots_adjust(
    left=0.09,
    right=0.95,
    top=0.85,
    bottom=0.16,
    hspace=0.38,
    wspace=0.30
)


# 9. Exportación

os.makedirs(
    "outputs/figures",
    exist_ok=True
)

output = (
    "outputs/figures/"
    "macro_wdi_analysis_dashboard.png"
)

fig.savefig(
    output,
    dpi=300,
    bbox_inches="tight",
    facecolor=P["background"],
    edgecolor=P["background"]
)

print(f"Visualización guardada: {output}")

plt.show()
