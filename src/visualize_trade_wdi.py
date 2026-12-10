
import os

import pandas as pd
import matplotlib.pyplot as plt

from matplotlib.lines import Line2D
from matplotlib.ticker import MultipleLocator

from src.visual_theme import (
    PALETA_MDA as P,
    apply_mda_theme,
    add_umbral_signature
)


INPUT = "data/processed/trade_wdi_indicadores_derivados.csv"

OUTPUT = (
    "outputs/figures/"
    "MDA_comercio_internacional_integracion.png"
)


def main():

    # 1. Carga de datos

    df = pd.read_csv(INPUT)

    df = df.sort_values("anio").reset_index(drop=True)

    anios = df["anio"]


    # 2. Configuración visual | UMBRAL

    apply_mda_theme()

    EXPORT = P["export"]
    IMPORT = P["import"]
    POSITIVO = P["production"]
    NEGATIVO = P["negative"]
    TEXTO = P["text"]
    GRIS = P["muted"]

    fig, axes = plt.subplots(
        3, 2,
        figsize=(18, 12),
        sharex=True
    )

    ax1, ax2, ax3, ax4, ax5, ax6 = axes.flatten()


    # 3. Exportaciones e importaciones nominales

    exportaciones = (
        df["exportaciones_usd_corrientes"] / 1e9
    )

    importaciones = (
        df["importaciones_usd_corrientes"] / 1e9
    )

    ax1.plot(
        anios,
        exportaciones,
        color=EXPORT,
        linewidth=2.6,
        label="Exportaciones"
    )

    ax1.plot(
        anios,
        importaciones,
        color=IMPORT,
        linewidth=2.6,
        label="Importaciones"
    )

    ax1.fill_between(
        anios,
        exportaciones,
        importaciones,
        color=GRIS,
        alpha=0.10
    )

    ax1.set_ylabel(
        "Miles de millones de USD corrientes"
    )

    ax1.legend(
        loc="upper left"
    )


    # 4. Balanza de bienes y servicios

    saldo = df["saldo_comercial_mmd_usd"]

    colores = [
        POSITIVO if valor >= 0 else NEGATIVO
        for valor in saldo
    ]

    ax2.bar(
        anios,
        saldo,
        color=colores,
        width=0.78,
        zorder=3
    )

    ax2.axhline(
        0,
        color=GRIS,
        linewidth=0.9
    )

    ax2.set_ylabel(
        "Miles de millones de USD corrientes"
    )


    # 5. Crecimiento real acumulado

    series = [
        (
            "exportaciones_reales_indice_1994",
            "Exportaciones reales",
            EXPORT
        ),
        (
            "importaciones_reales_indice_1994",
            "Importaciones reales",
            IMPORT
        )
    ]

    for columna, etiqueta, color in series:

        ax3.plot(
            anios,
            df[columna],
            color=color,
            linewidth=2.6,
            label=etiqueta
        )

        ultimo = df[columna].iloc[-1]

        ax3.annotate(
            f"{ultimo:.1f}",
            (anios.iloc[-1], ultimo),
            xytext=(7, 0),
            textcoords="offset points",
            color=color,
            fontweight="bold",
            va="center"
        )

    ax3.axhline(
        100,
        color=GRIS,
        linestyle="--",
        linewidth=1
    )

    ax3.set_ylabel(
        "Índice 1994 = 100"
    )

    ax3.legend(
        loc="upper left"
    )


    # 6. Apertura comercial

    ax4.stackplot(
        anios,
        df["exportaciones_pct_pib"],
        df["importaciones_pct_pib"],
        colors=[EXPORT, IMPORT],
        alpha=0.72,
        labels=[
            "Exportaciones / PIB",
            "Importaciones / PIB"
        ]
    )

    ax4.plot(
        anios,
        df["apertura_comercial_pct_pib"],
        color=TEXTO,
        linewidth=2,
        label="Apertura total"
    )

    ax4.set_ylabel(
        "% del PIB"
    )

    ax4.set_ylim(bottom=0)

    ax4.legend(
        loc="upper left"
    )


    # 7. Tasa de cobertura comercial

    cobertura = df["cobertura_comercial_pct"]

    ax5.plot(
        anios,
        cobertura,
        color=POSITIVO,
        linewidth=2.6,
        zorder=3
    )

    # Área de superávit

    ax5.fill_between(
        anios,
        cobertura,
        100,
        where=cobertura >= 100,
        color=POSITIVO,
        alpha=0.24,
        interpolate=True
    )

    # Área de déficit

    ax5.fill_between(
        anios,
        cobertura,
        100,
        where=cobertura < 100,
        color=NEGATIVO,
        alpha=0.20,
        interpolate=True
    )

    ax5.axhline(
        100,
        color=GRIS,
        linestyle="--",
        linewidth=1
    )

    ultimo = cobertura.iloc[-1]

    ax5.annotate(
        f"{ultimo:.2f}%",
        (anios.iloc[-1], ultimo),
        xytext=(7, 0),
        textcoords="offset points",
        va="center",
        fontweight="bold",
        color=TEXTO
    )

    ax5.set_ylabel(
        "Exportaciones / importaciones (%)"
    )


    # 8. Crecimiento y ciclos comerciales

    series_ciclo = [
        (
            "crecimiento_exportaciones_pct",
            "crecimiento_exportaciones_mm5_pct",
            "Exportaciones",
            EXPORT
        ),
        (
            "crecimiento_importaciones_pct",
            "crecimiento_importaciones_mm5_pct",
            "Importaciones",
            IMPORT
        )
    ]

    for anual, media, etiqueta, color in series_ciclo:

        # Crecimiento anual

        ax6.plot(
            anios,
            df[anual],
            color=color,
            linewidth=1.4,
            alpha=0.60,
            label=etiqueta
        )

        # Media móvil de cinco años

        ax6.plot(
            anios,
            df[media],
            color=color,
            linewidth=2.5,
            linestyle="--",
            label=f"{etiqueta} MM5"
        )

    ax6.axhline(
        0,
        color=GRIS,
        linewidth=0.9
    )

    ax6.set_ylabel(
        "Crecimiento real anual (%)"
    )

    # Organización de la leyenda

    handles, labels = ax6.get_legend_handles_labels()

    orden = [0, 2, 1, 3]

    ax6.legend(
        [handles[i] for i in orden],
        [labels[i] for i in orden],
        loc="upper right",
        ncol=2,
        fontsize=9
    )


    # 9. Periodos de crisis económica

    crisis = [1995, 2009, 2020]

    for ax in [ax2, ax6]:

        for anio in crisis:

            ax.axvspan(
                anio - 0.5,
                anio + 0.5,
                color=NEGATIVO,
                alpha=0.10,
                zorder=0
            )


    # 10. Títulos y formato general

    titulos = [
        "01 | Exportaciones e importaciones",
        "02 | Balanza de bienes y servicios",
        "03 | Crecimiento real acumulado",
        "04 | Apertura comercial",
        "05 | Tasa de cobertura comercial",
        "06 | Crecimiento y ciclos comerciales"
    ]

    for ax, titulo in zip(
        axes.flatten(),
        titulos
    ):

        ax.set_title(
            titulo,
            loc="left",
            fontsize=13,
            pad=10
        )

        ax.set_xlim(1993, 2029)

        ax.xaxis.set_major_locator(
            MultipleLocator(5)
        )

        ax.spines["top"].set_visible(False)

        ax.spines["right"].set_visible(False)

        ax.grid(
            axis="y",
            color=P["grid"],
            alpha=0.65,
            linewidth=0.7
        )

        ax.grid(
            axis="x",
            visible=False
        )

        ax.set_axisbelow(True)

        ax.tick_params(
            axis="both",
            colors=GRIS,
            length=3
        )


    # 11. Identidad editorial | UMBRAL

    fig.suptitle(
        "MÉXICO DEBAJO DEL AGUA",
        fontsize=26,
        fontweight="bold",
        color=TEXTO,
        y=0.98
    )

    fig.text(
        0.5,
        0.925,
        "Comercio internacional e integración económica | 1994–2025",
        ha="center",
        fontsize=14,
        color=GRIS
    )


    # Fuente de información

    fig.text(
        0.07,
        0.025,
        "Fuente: Banco Mundial (WDI) | "
        "Bienes y servicios | Elaboración propia",
        fontsize=9,
        color=GRIS
    )


    # Línea editorial inferior

    fig.add_artist(
        Line2D(
            [0.07, 0.96],
            [0.048, 0.048],
            transform=fig.transFigure,
            color=P["grid"],
            linewidth=0.8
        )
    )


    # Firma editorial

    add_umbral_signature(
        fig,
        "MDA-03",
        y=0.025
    )


    # Distribución de paneles

    fig.subplots_adjust(
        left=0.09,
        right=0.95,
        top=0.865,
        bottom=0.10,
        hspace=0.32,
        wspace=0.24
    )


    # 12. Exportación

    os.makedirs(
        "outputs/figures",
        exist_ok=True
    )

    fig.savefig(
        OUTPUT,
        dpi=300,
        bbox_inches="tight",
        facecolor=P["background"],
        edgecolor=P["background"]
    )

    print(f"Visualización guardada: {OUTPUT}")

    plt.show()


if __name__ == "__main__":
    main()
