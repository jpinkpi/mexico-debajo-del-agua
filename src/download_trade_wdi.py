
import os
import pandas as pd

from src.download_macro_wdi import descargar_serie


# 1. Configuracion

OUTPUT = "data/processed/mexico_trade_anual_1994_2025.csv"

SERIES = {
    "NE.EXP.GNFS.CD": "exportaciones_usd_corrientes",
    "NE.IMP.GNFS.CD": "importaciones_usd_corrientes",
    "NE.EXP.GNFS.KD": "exportaciones_usd_constantes_2015",
    "NE.IMP.GNFS.KD": "importaciones_usd_constantes_2015",
    "NE.EXP.GNFS.ZS": "exportaciones_pct_pib",
    "NE.IMP.GNFS.ZS": "importaciones_pct_pib",
    "NE.EXP.GNFS.KD.ZG": "crecimiento_exportaciones_pct",
    "NE.IMP.GNFS.KD.ZG": "crecimiento_importaciones_pct",
    "NE.TRD.GNFS.ZS": "apertura_comercial_pct_pib",
    "BX.KLT.DINV.WD.GD.ZS": "ied_neta_recibida_pct_pib",
}


def main():

    # 2. Construir tabla de referencia

    anios_esperados = list(range(1994, 2026))

    trade = pd.DataFrame({
        "anio": anios_esperados
    })

    # 3. Descargar indicadores

    for codigo, columna in SERIES.items():

        datos = descargar_serie(codigo, columna)

        trade = trade.merge(
            datos,
            on="anio",
            how="outer",
            validate="one_to_one"
        )

    trade = trade.sort_values(
        "anio"
    ).reset_index(drop=True)

    # 4. Validacion de estructura

    if trade["anio"].tolist() != anios_esperados:

        raise ValueError(
            "Se esperaba exactamente el periodo 1994-2025."
        )

    columnas = ["anio", *SERIES.values()]

    if trade.columns.tolist() != columnas:

        raise ValueError(
            "La estructura de columnas es incorrecta."
        )

    # 5. Validacion de valores faltantes

    faltantes = trade.isna().sum()

    print("\nVALORES FALTANTES")
    print(faltantes.to_string())

    incompletas = trade.loc[
        trade.isna().any(axis=1)
    ]

    if not incompletas.empty:

        print("\nADVERTENCIA: Observaciones incompletas")

        print(
            incompletas.to_string(index=False)
        )

    # 6. Resumen de datos

    print(
        f"\nTabla comercial: {len(trade)} anios "
        f"x {len(SERIES)} indicadores"
    )

    print("\nPRIMERAS OBSERVACIONES")
    print(trade.head(3).to_string(index=False))

    print("\nULTIMAS OBSERVACIONES")
    print(trade.tail(3).to_string(index=False))

    print("\nDIMENSIONES")
    print(trade.shape)

    # 7. Almacenamiento

    os.makedirs("data/processed", exist_ok=True)

    trade.to_csv(
        OUTPUT,
        index=False,
        encoding="utf-8"
    )

    print(f"\nArchivo guardado: {OUTPUT}")


if __name__ == "__main__":
    main()
