
import os
import pandas as pd

from src.download_macro_wdi import descargar_serie


# 1. Configuracion

OUTPUT = (
    "data/processed/"
    "mexico_productive_anual_1994_2025.csv"
)

OUTPUT_TABLES = "outputs/tables"

SERIES = {
    # Dimension economica y demografica
    "NY.GDP.MKTP.KD": "pib_real_usd_2015",
    "SP.POP.TOTL": "poblacion_total",

    # Inversion productiva
    "NE.GDI.FTOT.KD": "fbcf_usd_constantes_2015",
    "NE.GDI.FTOT.ZS": "fbcf_pct_pib",

    # Estructura manufacturera
    "NV.IND.MANF.KD": "manufactura_usd_constantes_2015",
    "NV.IND.MANF.ZS": "manufactura_pct_pib",

    # Productividad laboral
    "SL.GDP.PCAP.EM.KD": "productividad_laboral_ppa_2021",

    # Competitividad internacional
    "PX.REX.REER": "tipo_cambio_real_efectivo_2010",
    "TT.PRI.MRCH.XD.WD": "terminos_intercambio_2015",
}


def main():

    # 2. Tabla de referencia

    anios_esperados = list(range(1994, 2026))

    productive = pd.DataFrame({
        "anio": anios_esperados
    })

    # 3. Descargar y consolidar indicadores

    for codigo, columna in SERIES.items():

        datos = descargar_serie(codigo, columna)

        productive = productive.merge(
            datos,
            on="anio",
            how="outer",
            validate="one_to_one"
        )

    productive = productive.sort_values(
        "anio"
    ).reset_index(drop=True)

    # 4. Validar estructura

    if productive["anio"].tolist() != anios_esperados:
        raise ValueError("Periodo temporal incorrecto.")

    columnas = ["anio", *SERIES.values()]

    if productive.columns.tolist() != columnas:
        raise ValueError("Estructura de columnas incorrecta.")

    # 5. Evaluar cobertura temporal

    cobertura = []

    for codigo, columna in SERIES.items():

        disponibles = productive.loc[
            productive[columna].notna(),
            "anio"
        ]

        faltantes = productive.loc[
            productive[columna].isna(),
            "anio"
        ].tolist()

        cobertura.append({
            "codigo_wdi": codigo,
            "variable": columna,
            "primer_anio": disponibles.min(),
            "ultimo_anio": disponibles.max(),
            "observaciones": len(disponibles),
            "faltantes": len(faltantes),
            "cobertura_pct":
                len(disponibles) / len(productive) * 100,
            "anios_faltantes":
                ", ".join(map(str, faltantes))
        })

    cobertura = pd.DataFrame(cobertura)

    print("\nCOBERTURA TEMPORAL")
    print(cobertura.round(2).to_string(index=False))

    # 6. Validacion de valores faltantes

    print("\nVALORES FALTANTES")
    print(productive.isna().sum().to_string())

    # 7. Inspeccion de resultados

    print("\nPRIMERAS OBSERVACIONES")
    print(productive.head(3).to_string(index=False))

    print("\nULTIMAS OBSERVACIONES")
    print(productive.tail(3).to_string(index=False))

    print("\nDIMENSIONES")
    print(productive.shape)

    # 8. Exportar datos

    os.makedirs("data/processed", exist_ok=True)
    os.makedirs(OUTPUT_TABLES, exist_ok=True)

    productive.to_csv(
        OUTPUT,
        index=False,
        encoding="utf-8"
    )

    cobertura.to_csv(
        f"{OUTPUT_TABLES}/productive_wdi_cobertura.csv",
        index=False,
        encoding="utf-8"
    )

    print(f"\nArchivo guardado: {OUTPUT}")
    print("Reporte de cobertura guardado correctamente.")


if __name__ == "__main__":
    main()
