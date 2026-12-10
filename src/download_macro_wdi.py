import os
import pandas as pd
import requests

API = "https://api.worldbank.org/v2/country/MEX/indicator"
PARAMETROS = {
    "source": 2,
    "date": "1994:2025",
    "format": "json",
    "per_page": 100,
}


def descargar_serie(codigo, columna):
    # Una consulta devuelve metadatos y una lista de observaciones.
    respuesta = requests.get(f"{API}/{codigo}", params=PARAMETROS, timeout=30)
    respuesta.raise_for_status()
    contenido = respuesta.json()

    if (
        not isinstance(contenido, list)
        or len(contenido) != 2
        or not isinstance(contenido[0], dict)
        or not isinstance(contenido[1], list)
        or not contenido[1]
    ):
        raise ValueError(f"{codigo}: respuesta inesperada de WDI: {str(contenido)[:300]}")

    metadatos, observaciones = contenido
    print(f"{codigo}: {len(observaciones)} registros; páginas: {metadatos.get('pages')}")

    df = pd.DataFrame(observaciones)[["date", "value"]].rename(
        columns={"date": "anio", "value": columna}
    )
    df["anio"] = df["anio"].astype(int)
    df[columna] = pd.to_numeric(df[columna])
    return df
if __name__ == "__main__":
    series = {
        "NY.GDP.MKTP.KD.ZG": "crecimiento_pib_real_pct",
        "FP.CPI.TOTL.ZG": "inflacion_ipc_pct",
        "NY.GDP.PCAP.KD": "pib_per_capita_usd_2015",
        "SL.UEM.TOTL.ZS": "desempleo_oit_pct",
        "PA.NUS.FCRF": "tipo_cambio_mxn_por_usd",
        "NE.RSB.GNFS.ZS": "saldo_bienes_servicios_pct_pib",
    }

    anios_esperados = list(range(1994, 2026))
    macro = pd.DataFrame({"anio": anios_esperados})

    for codigo, columna in series.items():
        datos = descargar_serie(codigo, columna)
        macro = macro.merge(datos, on="anio", how="outer", validate="one_to_one")

    macro = macro.sort_values("anio").reset_index(drop=True)

    if macro["anio"].tolist() != anios_esperados:
        raise ValueError("Se esperaba exactamente el periodo 1994–2025.")

    columnas = ["anio", *series.values()]
    if len(series) != 6 or macro.columns.tolist() != columnas:
        raise ValueError("Se esperaban seis indicadores y una columna de año.")

    incompletas = macro.loc[macro.isna().any(axis=1)]
    if not incompletas.empty:
        raise ValueError("Hay observaciones faltantes:\n" + incompletas.to_string(index=False))

        # Guardar datos procesados
    os.makedirs("data/processed", exist_ok=True)

    output_path = "data/processed/mexico_macro_anual_1994_2025.csv"

    macro.to_csv(output_path, index=False, encoding="utf-8")

    print(f"\nArchivo guardado correctamente: {output_path}")

    print(f"\nTabla validada: {len(macro)} años únicos × {len(series)} indicadores")
    print(macro.tail(3).to_string(index=False))