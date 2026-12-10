import os

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import MultipleLocator, PercentFormatter

from src.visual_theme import (
    PALETA_MDA as P, mda_theme, add_umbral_signature
)

INPUT = "data/processed/mexico_productive_anual_1994_2025.csv"
TRADE = "data/processed/mexico_trade_anual_1994_2025.csv"
OUTPUT = "data/processed/productive_wdi_indicadores_derivados.csv"
OUTPUT_TABLES = "outputs/tables"
OUTPUT_FIGURES = "outputs/figures"
ANIOS = list(range(1994, 2026))


def analizar_productive(df):
    # 1. Validación temporal y de cobertura
    df = df.sort_values("anio").reset_index(drop=True).copy()
    if df["anio"].tolist() != ANIOS:
        raise ValueError("Periodo temporal incorrecto.")
    obligatorias = [c for c in df.columns if c != "terminos_intercambio_2015"]
    if df[obligatorias].isna().any().any():
        raise ValueError("Hay datos obligatorios faltantes.")
    poblacion = df["poblacion_total"]
    if (poblacion <= 0).any():
        raise ValueError("La población debe ser positiva.")

    # 2. Indicadores reales por habitante
    df["pib_pc_calculado_usd_2015"] = df["pib_real_usd_2015"] / poblacion
    df["fbcf_real_pc_usd_2015"] = df["fbcf_usd_constantes_2015"] / poblacion
    df["manufactura_real_pc_usd_2015"] = df["manufactura_usd_constantes_2015"] / poblacion

    # 3. Índices y variaciones anuales
    series = {
        "pib_real_usd_2015": "pib_real",
        "poblacion_total": "poblacion",
        "fbcf_usd_constantes_2015": "fbcf_real",
        "manufactura_usd_constantes_2015": "manufactura_real",
        "productividad_laboral_ppa_2021": "productividad_laboral",
        "tipo_cambio_real_efectivo_2010": "tipo_cambio_real",
        "pib_pc_calculado_usd_2015": "pib_pc_calculado",
        "fbcf_real_pc_usd_2015": "fbcf_real_pc",
        "manufactura_real_pc_usd_2015": "manufactura_real_pc"
    }
    resultados = []
    periodos = int(df["anio"].iloc[-1] - df["anio"].iloc[0])
    for columna, nombre in series.items():
        inicial, final = df[columna].iloc[[0, -1]]
        if not np.isfinite(df[columna]).all() or (df[columna] <= 0).any():
            raise ValueError(f"Valores inválidos: {columna}")
        df[f"{nombre}_indice_1994"] = df[columna] / inicial * 100
        df[f"{nombre}_variacion_pct"] = df[columna].pct_change(fill_method=None) * 100
        resultados.append({
            "indicador": nombre, "valor_inicial": inicial,
            "valor_final": final,
            "crecimiento_acumulado_pct": (final / inicial - 1) * 100,
            "cagr_pct": ((final / inicial) ** (1 / periodos) - 1) * 100
        })
    # 4. Cambios de participación y términos de intercambio
    df["variacion_fbcf_pct_pib_pp"] = df["fbcf_pct_pib"].diff()
    df["variacion_manufactura_pct_pib_pp"] = df["manufactura_pct_pib"].diff()
    df["terminos_intercambio_variacion_pct"] = df["terminos_intercambio_2015"].pct_change(fill_method=None) * 100
    estructura = []
    for columna in ["fbcf_pct_pib", "manufactura_pct_pib"]:
        inicial, final = df[columna].iloc[[0, -1]]
        estructura.append({"indicador": columna, "valor_1994_pct": inicial,
                           "valor_2025_pct": final, "cambio_pp": final - inicial})
    return df, pd.DataFrame(resultados), pd.DataFrame(estructura)


def encabezado_y_pie(fig, titulo, subtitulo, codigo, nota=None):
    # Firma y jerarquía coherentes con los dashboards UMBRAL
    fig.suptitle("MÉXICO DEBAJO DEL AGUA", fontsize=26, fontweight="bold",
                 y=0.975, va="top", color=P["text"])
    fig.text(0.5, 0.885, titulo, ha="center", va="center",
             fontsize=19, fontweight="bold", color=P["text"])
    fig.text(0.5, 0.835, subtitulo, ha="center", va="center",
             fontsize=12, color=P["muted"])
    if nota:
        fig.text(0.07, 0.095, nota, fontsize=9, color=P["muted"], va="bottom")
    fig.add_artist(Line2D([0.07, 0.96], [0.055, 0.055],
                           transform=fig.transFigure, color=P["grid"], linewidth=0.8))
    fig.text(0.07, 0.025, "Fuente: Banco Mundial (WDI) | Elaboración propia",
             fontsize=9, color=P["muted"])
    add_umbral_signature(fig, codigo, y=0.025)
def formato_barras(ax):
    ax.grid(axis="x", color=P["grid"], alpha=0.65, linewidth=0.7)
    ax.grid(axis="y", visible=False)
    ax.set_axisbelow(True)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.tick_params(axis="y", length=0, labelsize=12, colors=P["text"])
    ax.tick_params(axis="x", length=3, colors=P["muted"])


def guardar_figura(fig, nombre):
    os.makedirs(OUTPUT_FIGURES, exist_ok=True)
    ruta = os.path.join(OUTPUT_FIGURES, nombre)
    fig.savefig(ruta, dpi=300, facecolor=P["background"], edgecolor=P["background"])
    print(f"Visualización guardada: {ruta}")

def visualizar_transformacion_productiva(resumen):
    # MDA-04 | Crecimiento acumulado
    indicadores = {
        "pib_real": "PIB real total", "manufactura_real": "Manufactura real",
        "fbcf_real": "Inversión real", "poblacion": "Población",
        "pib_pc_calculado": "PIB real per cápita",
        "productividad_laboral": "Productividad laboral"
    }
    datos = resumen.set_index("indicador").loc[list(indicadores)].copy()
    datos["etiqueta"] = datos.index.map(indicadores)
    datos = datos.sort_values("crecimiento_acumulado_pct")
    valores = datos["crecimiento_acumulado_pct"]
    colores = [P["production"] if v >= 0 else P["negative"] for v in valores]
    with mda_theme():
        fig, ax = plt.subplots(figsize=(14, 8))
        barras = ax.barh(datos["etiqueta"], valores, color=colores, height=0.60)
        ax.bar_label(barras, labels=[f"{v:+.2f}%" for v in valores],
                     padding=8, fontsize=12, fontweight="bold", color=P["text"])
        ax.axvline(0, color=P["muted"], linewidth=1, zorder=3)
        ax.set_xlim(min(0, valores.min()) - 14, max(0, valores.max()) + 15)
        ax.xaxis.set_major_locator(MultipleLocator(10))
        ax.xaxis.set_major_formatter(PercentFormatter(xmax=100, decimals=0))
        ax.set_xlabel("Crecimiento acumulado", labelpad=10)
        formato_barras(ax)
        encabezado_y_pie(fig, "Transformación productiva de México",
                          "Variación acumulada | 1994–2025", "MDA-04")
        fig.subplots_adjust(left=0.26, right=0.94, top=0.77, bottom=0.17)
        guardar_figura(fig, "MDA_transformacion_productiva.png")
def visualizar_divergencia_economica(productive):
    # MDA-05 | Comparación mediante índices base 1994
    trade = pd.read_csv(TRADE)
    columnas = ["anio", "exportaciones_usd_constantes_2015", "importaciones_usd_constantes_2015"]
    df = productive.merge(trade[columnas], on="anio", how="inner", validate="one_to_one")
    df = df.sort_values("anio").reset_index(drop=True)
    if df["anio"].tolist() != ANIOS:
        raise ValueError("Periodo temporal incorrecto en la unión comercial.")
    df["exportaciones_reales_pc"] = df["exportaciones_usd_constantes_2015"] / df["poblacion_total"]
    df["importaciones_reales_pc"] = df["importaciones_usd_constantes_2015"] / df["poblacion_total"]
    indicadores = [
        ("exportaciones_reales_pc", "Exportaciones reales por habitante", "export"),
        ("importaciones_reales_pc", "Importaciones reales por habitante", "import"),
        ("pib_pc_calculado_usd_2015", "PIB real per cápita", "production"),
        ("manufactura_real_pc_usd_2015", "Manufactura real por habitante", "production"),
        ("fbcf_real_pc_usd_2015", "Inversión real por habitante", "production"),
        ("productividad_laboral_ppa_2021", "Productividad laboral", "production")
    ]
    resultados = []
    for columna, nombre, rol in indicadores:
        if not np.isfinite(df[columna]).all() or (df[columna] <= 0).any():
            raise ValueError(f"Valores inválidos en {columna}")
        indice = df[columna].iloc[-1] / df[columna].iloc[0] * 100
        resultados.append({"indicador": nombre, "indice": indice,
                           "crecimiento_pct": indice - 100,
                           "color": P["negative"] if indice < 100 else P[rol]})
    divergencia = pd.DataFrame(resultados).sort_values("indice")
    with mda_theme():
        fig, ax = plt.subplots(figsize=(14, 8))
        barras = ax.barh(divergencia["indicador"], divergencia["indice"],
                        color=divergencia["color"], height=0.60)
        for barra, valor in zip(barras, divergencia["indice"]):
            # Evitar que la etiqueta de un índice cercano a 100 cruce la referencia.
            posicion = max(valor, 100) if 85 <= valor < 100 else valor
            ax.annotate(f"{valor:.1f}",
                        (posicion, barra.get_y() + barra.get_height() / 2),
                        xytext=(8, 0), textcoords="offset points", va="center",
                        fontsize=12, fontweight="bold", color=P["text"])
        ax.axvline(100, color=P["accent"], linestyle="--", linewidth=1.2, zorder=4)
        ax.set_xlim(0, max(400, divergencia["indice"].max() + 40))
        ax.xaxis.set_major_locator(MultipleLocator(50))
        ax.set_xlabel("Índice 1994 = 100 | Nivel alcanzado en 2025", labelpad=10)
        formato_barras(ax)
        encabezado_y_pie(fig, "La divergencia económica mexicana",
                          "Integración comercial y desarrollo productivo interno | 1994–2025", "MDA-05",
                          nota="La línea discontinua indica el nivel de 1994. Comercio: flujos brutos reales; PIB y manufactura: valor agregado.\nProductividad: producción por persona empleada, no por habitante.")
        fig.subplots_adjust(left=0.33, right=0.94, top=0.77, bottom=0.24)
        guardar_figura(fig, "MDA_divergencia_economica.png")
    print("\nDIVERGENCIA ECONÓMICA")
    print(divergencia[["indicador", "indice", "crecimiento_pct"]].round(2).to_string(index=False))

def main():
    productive, resumen, estructura = analizar_productive(pd.read_csv(INPUT))
    print("\nRESUMEN PRODUCTIVO 1994-2025")
    print(resumen.round(2).to_string(index=False))
    print("\nESTRUCTURA ECONÓMICA")
    print(estructura.round(2).to_string(index=False))
    print("\nVALORES FALTANTES")
    print(productive.isna().sum().to_string())
    print("\nDIMENSIONES FINALES")
    print(productive.shape)
    os.makedirs(OUTPUT_TABLES, exist_ok=True)
    productive.to_csv(OUTPUT, index=False, encoding="utf-8")
    resumen.to_csv(f"{OUTPUT_TABLES}/productive_wdi_resumen.csv", index=False)
    estructura.to_csv(f"{OUTPUT_TABLES}/productive_wdi_estructura.csv", index=False)
    print("\nArchivos productivos guardados correctamente.")
    visualizar_transformacion_productiva(resumen)
    visualizar_divergencia_economica(productive)
    plt.show()


if __name__ == "__main__":
    main()