
import os
import pandas as pd


INPUT = "data/processed/mexico_trade_anual_1994_2025.csv"

OUTPUT = "data/processed/trade_wdi_indicadores_derivados.csv"

OUTPUT_TABLES = "outputs/tables"


def analizar_trade(df):

    df = df.sort_values("anio").reset_index(drop=True).copy()

    # 1. Validacion de datos

    if df["anio"].tolist() != list(range(1994, 2026)):
        raise ValueError("Periodo temporal incorrecto.")

    if df.isna().any().any():
        raise ValueError("Existen valores faltantes.")

    x = df["exportaciones_usd_corrientes"]
    m = df["importaciones_usd_corrientes"]

    x_real = df["exportaciones_usd_constantes_2015"]
    m_real = df["importaciones_usd_constantes_2015"]

    if (df[[x.name, m.name, x_real.name, m_real.name]] <= 0).any().any():
        raise ValueError("Los flujos comerciales deben ser positivos.")

    # 2. Balanza e intercambio comercial

    df["saldo_comercial_usd"] = x - m

    df["intercambio_comercial_usd"] = x + m

    df["saldo_comercial_mmd_usd"] = (
        df["saldo_comercial_usd"] / 1e9
    )

    df["intercambio_comercial_mmd_usd"] = (
        df["intercambio_comercial_usd"] / 1e9
    )

    # 3. Indicadores relativos

    df["saldo_comercial_pct_pib"] = (
        df["exportaciones_pct_pib"]
        - df["importaciones_pct_pib"]
    )

    df["cobertura_comercial_pct"] = (
        x / m * 100
    )

    df["saldo_comercial_relativo_pct"] = (
        (x - m) / (x + m) * 100
    )

    # 4. Validar apertura comercial

    apertura_calculada = (
        df["exportaciones_pct_pib"]
        + df["importaciones_pct_pib"]
    )

    diferencia = (
        apertura_calculada
        - df["apertura_comercial_pct_pib"]
    ).abs()

    if (diferencia > 0.01).any():
        print("ADVERTENCIA: Diferencias en apertura comercial.")

    # 5. Indices reales base 1994 = 100

    df["exportaciones_reales_indice_1994"] = (
        x_real / x_real.iloc[0] * 100
    )

    df["importaciones_reales_indice_1994"] = (
        m_real / m_real.iloc[0] * 100
    )

    # 6. Crecimiento nominal interanual

    df["crecimiento_exportaciones_nominales_pct"] = (
        x.pct_change(fill_method=None) * 100
    )

    df["crecimiento_importaciones_nominales_pct"] = (
        m.pct_change(fill_method=None) * 100
    )

    # 7. Medias moviles de cinco anios

    df["crecimiento_exportaciones_mm5_pct"] = (
        df["crecimiento_exportaciones_pct"]
        .rolling(window=5).mean()
    )

    df["crecimiento_importaciones_mm5_pct"] = (
        df["crecimiento_importaciones_pct"]
        .rolling(window=5).mean()
    )

    # 8. Matriz de correlaciones

    variables = [
        "crecimiento_exportaciones_pct",
        "crecimiento_importaciones_pct",
        "apertura_comercial_pct_pib",
        "saldo_comercial_pct_pib",
        "ied_neta_recibida_pct_pib"
    ]

    correlaciones = df[variables].corr(
        method="pearson"
    )

    return df, correlaciones


def calcular_cagr(inicial, final, periodos):

    return (
        (final / inicial) ** (1 / periodos) - 1
    ) * 100


def generar_resumen(df):

    primero = df.iloc[0]
    ultimo = df.iloc[-1]

    periodos = int(
        ultimo["anio"] - primero["anio"]
    )

    variables = {
        "Exportaciones reales":
            "exportaciones_usd_constantes_2015",

        "Importaciones reales":
            "importaciones_usd_constantes_2015",

        "Exportaciones nominales":
            "exportaciones_usd_corrientes",

        "Importaciones nominales":
            "importaciones_usd_corrientes"
    }

    resultados = []

    for indicador, columna in variables.items():

        inicial = primero[columna]
        final = ultimo[columna]

        resultados.append({
            "indicador": indicador,
            "valor_inicial_usd": inicial,
            "valor_final_usd": final,
            "crecimiento_acumulado_pct":
                (final / inicial - 1) * 100,
            "cagr_pct":
                calcular_cagr(inicial, final, periodos)
        })

    return pd.DataFrame(resultados)


def main():

    trade = pd.read_csv(INPUT)

    trade, correlaciones = analizar_trade(trade)

    resumen = generar_resumen(trade)

    primero = trade.iloc[0]
    ultimo = trade.iloc[-1]

    # 9. Resultados

    print("\nRESUMEN DE COMERCIO INTERNACIONAL")

    print(
        resumen.round(2).to_string(index=False)
    )

    print("\nBALANZA COMERCIAL")

    for fila in [primero, ultimo]:

        print(f"\nAnio: {int(fila['anio'])}")

        print(
            f"Saldo comercial: "
            f"{fila['saldo_comercial_mmd_usd']:.2f} "
            f"miles de millones USD"
        )

        print(
            f"Intercambio comercial: "
            f"{fila['intercambio_comercial_mmd_usd']:.2f} "
            f"miles de millones USD"
        )

        print(
            f"Cobertura comercial: "
            f"{fila['cobertura_comercial_pct']:.2f}%"
        )

        print(
            f"Apertura comercial: "
            f"{fila['apertura_comercial_pct_pib']:.2f}%"
        )

    print("\nMATRIZ DE CORRELACIONES")

    print(
        correlaciones.round(3).to_string()
    )

    print("\nDIMENSIONES FINALES")
    print(trade.shape)

    # 10. Exportar resultados

    os.makedirs(OUTPUT_TABLES, exist_ok=True)

    trade.to_csv(
        OUTPUT,
        index=False,
        encoding="utf-8"
    )

    correlaciones.to_csv(
        f"{OUTPUT_TABLES}/trade_wdi_correlaciones.csv"
    )

    resumen.to_csv(
        f"{OUTPUT_TABLES}/trade_wdi_resumen.csv",
        index=False
    )

    print("\nArchivos comerciales guardados correctamente.")


if __name__ == "__main__":
    main()
