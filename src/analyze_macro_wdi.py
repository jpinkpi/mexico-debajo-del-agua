import os
import pandas as pd

INPUT = "data/processed/mexico_macro_anual_1994_2025.csv"
OUTPUT_DATA = "data/processed/macro_wdi_indicadores_derivados.csv"
OUTPUT_TABLES = "outputs/tables"


def analizar_macro(df):
    df = df.sort_values("anio").reset_index(drop=True).copy()

    if df["anio"].tolist() != list(range(1994, 2026)):
        raise ValueError("Se esperaba un registro por año de 1994 a 2025.")
    if df.isna().any().any():
        raise ValueError("La tabla original contiene valores faltantes.")

    # 1. Índices base 1994 = 100
    df["pib_pc_indice_1994"] = (
        df["pib_per_capita_usd_2015"] / df["pib_per_capita_usd_2015"].iloc[0] * 100
    )
    df["tipo_cambio_indice_1994"] = (
        df["tipo_cambio_mxn_por_usd"] / df["tipo_cambio_mxn_por_usd"].iloc[0] * 100
    )

    factores_precios = 1 + df["inflacion_ipc_pct"] / 100
    factores_precios.iloc[0] = 1.0
    df["ipc_indice_1994"] = 100 * factores_precios.cumprod()
    df["inflacion_acumulada_pct"] = df["ipc_indice_1994"] - 100

    # 2. Variaciones anuales y media móvil
    df["crecimiento_pib_pc_pct"] = (
        df["pib_per_capita_usd_2015"].pct_change(fill_method=None) * 100
    )
    df["variacion_tipo_cambio_pct"] = (
        df["tipo_cambio_mxn_por_usd"].pct_change(fill_method=None) * 100
    )
    df["variacion_desempleo_pp"] = df["desempleo_oit_pct"].diff()
    df["pib_real_media_movil_5a_pct"] = (
        df["crecimiento_pib_real_pct"].rolling(window=5).mean()
    )
    # 3. Correlaciones: muestra común de 1995 a 2025
    variables = [
        "crecimiento_pib_real_pct", "crecimiento_pib_pc_pct",
        "inflacion_ipc_pct", "variacion_desempleo_pp",
        "variacion_tipo_cambio_pct", "saldo_bienes_servicios_pct_pib",
    ]
    muestra = df[variables].dropna()
    correlaciones = muestra.corr(method="pearson")

    # 4. Ley de Okun: regresión lineal simple con intercepto
    x = muestra["crecimiento_pib_real_pct"]
    y = muestra["variacion_desempleo_pp"]
    if x.var() == 0 or y.var() == 0:
        raise ValueError("No hay variación suficiente para estimar la ley de Okun.")
    beta = x.cov(y) / x.var()
    alfa = y.mean() - beta * x.mean()
    r2 = x.corr(y) ** 2
    df["desempleo_variacion_estimada_pp"] = alfa + beta * df["crecimiento_pib_real_pct"]
    df.loc[df["variacion_desempleo_pp"].isna(), "desempleo_variacion_estimada_pp"] = float("nan")
    okun = pd.DataFrame([{"intercepto": alfa, "coeficiente_pib": beta,
                          "r2": r2, "observaciones": len(muestra)}])

    return df, correlaciones, okun


def main():
    macro = pd.read_csv(INPUT)
    macro, correlaciones, okun = analizar_macro(macro)

    # 5. Resumen de largo plazo
    ultimo = macro.iloc[-1]
    periodos = int(ultimo["anio"] - macro.iloc[0]["anio"])
    cagr = ((ultimo["pib_pc_indice_1994"] / 100) ** (1 / periodos) - 1) * 100
    print("\nRESUMEN MACROECONÓMICO")
    print(f"Crecimiento acumulado del PIB per cápita: {ultimo['pib_pc_indice_1994'] - 100:.2f}%")
    print(f"Crecimiento anual compuesto del PIB per cápita: {cagr:.2f}%")
    print(f"Inflación acumulada: {ultimo['inflacion_acumulada_pct']:.2f}%")
    print(f"Variación acumulada del tipo de cambio MXN/USD: {ultimo['tipo_cambio_indice_1994'] - 100:.2f}%")
    print("\nMATRIZ DE CORRELACIÓN")
    print(correlaciones.round(2).to_string())
    print("\nLEY DE OKUN")
    print(okun.round(4).to_string(index=False))

    # 6. Exportar resultados sin modificar el CSV original
    os.makedirs(OUTPUT_TABLES, exist_ok=True)
    macro.to_csv(OUTPUT_DATA, index=False)
    correlaciones.to_csv(f"{OUTPUT_TABLES}/macro_wdi_correlaciones.csv")
    okun.to_csv(f"{OUTPUT_TABLES}/macro_wdi_okun.csv", index=False)
    print("\nArchivos de análisis guardados correctamente.")


if __name__ == "__main__":
    main()