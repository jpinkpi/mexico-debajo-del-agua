
import os

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator, ScalarFormatter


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


# 2. Configuracion visual

plt.style.use("seaborn-v0_8-whitegrid")

VERDE = "#287D78"
ROJO = "#C25353"
AZUL = "#6086BB"
DORADO = "#C49B50"
GRIS = "#777777"

fig, axes = plt.subplots(
    2, 2,
    figsize=(18, 12)
)

ax1, ax2, ax3, ax4 = axes.flatten()


# 3. Indices macroeconomicos acumulados

series = [
    ("pib_pc_indice_1994", "PIB real per capita", VERDE),
    ("ipc_indice_1994", "Nivel de precios", ROJO),
    ("tipo_cambio_indice_1994", "Tipo de cambio", AZUL)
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
ax1.yaxis.set_major_formatter(ScalarFormatter())

ax1.axhline(
    100,
    color=GRIS,
    linestyle="--",
    linewidth=1
)

ax1.set_title(
    "01 | Evolucion macroeconomica acumulada",
    loc="left",
    fontweight="bold"
)

ax1.set_ylabel("Indice 1994 = 100 (escala log.)")
ax1.set_xlim(1993, 2029)
ax1.legend(frameon=False)


# 4. Crecimiento economico y media movil

colores = [
    VERDE if valor >= 0 else ROJO
    for valor in df["crecimiento_pib_real_pct"]
]

ax2.bar(
    df["anio"],
    df["crecimiento_pib_real_pct"],
    color=colores,
    alpha=0.75,
    label="Crecimiento anual"
)

ax2.plot(
    df["anio"],
    df["pib_real_media_movil_5a_pct"],
    color=DORADO,
    linewidth=2.8,
    label="Media movil de 5 anos"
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
        alpha=0.10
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
        fontsize=8
    )

ax2.axhline(0, color=GRIS, linewidth=0.8)

ax2.set_title(
    "02 | Crecimiento y ciclo economico",
    loc="left",
    fontweight="bold"
)

ax2.set_ylabel("Crecimiento real anual (%)")
ax2.margins(y=0.18)
ax2.legend(frameon=False)


# 5. Matriz de correlaciones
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
    cmap="RdBu",
    vmin=-1,
    vmax=1
)
ax3.set_anchor("C")

ax3.set_xticks(range(len(corr.columns)))
ax3.set_yticks(range(len(corr.index)))

ax3.set_xticklabels(
    corr.columns,
    rotation=35,
    ha="right",
    fontsize=9
)

ax3.set_yticklabels(
    corr.index,
    fontsize=9
)

for i in range(len(corr.index)):
    for j in range(len(corr.columns)):

        valor = corr.iloc[i, j]

        ax3.text(
            j,
            i,
            f"{valor:.2f}",
            ha="center",
            va="center",
            color="white" if abs(valor) > 0.6 else "black",
            fontsize=10
        )

fig.colorbar(
    imagen,
    ax=ax3,
    fraction=0.046,
    pad=0.04
)

ax3.grid(False)

ax3.set_title(
    "03 | Correlaciones de Pearson",
    loc="left",
    fontweight="bold"
)


# 6. Regresion de Okun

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

ax4.scatter(
    x,
    y,
    color=VERDE,
    alpha=0.75,
    s=55,
    label="Observaciones anuales"
)

x_linea = np.linspace(
    x.min(),
    x.max(),
    200
)

ax4.plot(
    x_linea,
    alfa + beta * x_linea,
    color=ROJO,
    linewidth=2,
    label="Regresion MCO"
)

# Destacar observaciones influyentes

for anio in [1995, 1996, 2020]:

    punto = muestra.loc[muestra["anio"] == anio]

    if punto.empty:
        continue

    gx = punto["crecimiento_pib_real_pct"].iloc[0]
    gy = punto["variacion_desempleo_pp"].iloc[0]

    estimado = alfa + beta * gx

    ax4.vlines(
        gx,
        min(gy, estimado),
        max(gy, estimado),
        color=ROJO,
        linestyle="--",
        alpha=0.7
    )

    ax4.scatter(
        gx,
        gy,
        color=ROJO,
        s=85,
        zorder=5
    )

    ax4.annotate(
        str(anio),
        (gx, gy),
        xytext=(7, 7),
        textcoords="offset points",
        fontsize=10,
        fontweight="bold"
    )

ax4.axhline(
    0,
    color=GRIS,
    linewidth=0.8,
    linestyle="--"
)

ax4.axvline(
    0,
    color=GRIS,
    linewidth=0.8,
    linestyle="--"
)

if beta != 0:

    umbral = -alfa / beta

    ax4.scatter(
        umbral,
        0,
        color=DORADO,
        s=90,
        zorder=6,
        label=f"Umbral: {umbral:.2f}%"
    )

texto = (
    f"Intercepto = {alfa:.4f}\n"
    f"Beta = {beta:.4f}\n"
    f"R² = {r2:.4f}\n"
    f"N = {len(muestra)}"
)

ax4.text(
    0.97,
    0.97,
    texto,
    transform=ax4.transAxes,
    ha="right",
    va="top",
    fontsize=10,
    bbox={
        "facecolor": "white",
        "edgecolor": "#DDDDDD",
        "alpha": 0.9
    }
)

ax4.set_title(
    "04 | Ley de Okun en Mexico",
    loc="left",
    fontweight="bold"
)

ax4.set_xlabel("Crecimiento del PIB real (%)")
ax4.set_ylabel("Variacion del desempleo (pp)")
ax4.legend(loc="lower left", frameon=False)


# 7. Ajustes generales

for ax in [ax1, ax2, ax4]:

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(alpha=0.2)

for ax in [ax1, ax2]:

    ax.xaxis.set_major_locator(MultipleLocator(5))

fig.suptitle(
    "MÉXICO DEBAJO DEL AGUA",
    fontsize=26,
    fontweight="bold",
    y=0.97
)

fig.text(
    0.5,
    0.91,
    "Análisis estadístico y económico | 1994–2025",
    ha="center",
    fontsize=15,
    color=GRIS
)

fig.text(
    0.07,
    0.025,
    "Fuente: Banco Mundial (WDI) | Elaboración propia",
    fontsize=10,
    color=GRIS
)

fig.subplots_adjust(
    left=0.07,
    right=0.95,
    top=0.86,
    bottom=0.09,
    hspace=0.40,
    wspace=0.30
)


# 8. Exportacion

os.makedirs("outputs/figures", exist_ok=True)

output = (
    "outputs/figures/"
    "macro_wdi_analysis_dashboard.png"
)

fig.savefig(
    output,
    dpi=300,
    bbox_inches="tight",
    facecolor="white"
)

print(f"Visualizacion guardada: {output}")

plt.show()
