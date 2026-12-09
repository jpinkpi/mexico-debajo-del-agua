# Diccionario de datos

## Indicadores macroeconómicos nacionales

**Fuente:** Banco Mundial — World Development Indicators (WDI).

**Frecuencia:** Anual.

**Cobertura geográfica:** México (MEX).

| Variable | Código WDI | Unidad | Descripción |
|---|---|---|---|
| anio | — | Año | Periodo de referencia de la observación. |
| crecimiento_pib_real_pct | NY.GDP.MKTP.KD.ZG | % | Crecimiento anual del PIB real. |
| inflacion_ipc_pct | FP.CPI.TOTL.ZG | % | Variación anual del índice de precios al consumidor. |
| pib_per_capita_usd_2015 | NY.GDP.PCAP.KD | USD constantes de 2015 | PIB real dividido entre la población. |
| desempleo_oit_pct | SL.UEM.TOTL.ZS | % | Desempleo como proporción de la fuerza laboral, estimación modelada de la OIT. |
| tipo_cambio_mxn_por_usd | PA.NUS.FCRF | MXN/USD | Tipo de cambio oficial promedio del periodo. |
| saldo_bienes_servicios_pct_pib | NE.RSB.GNFS.ZS | % del PIB | Exportaciones menos importaciones de bienes y servicios. |

## Extracción de datos

- Script: `src/download_macro_wdi.py`
- Método: API del Banco Mundial.
- API: https://api.worldbank.org/v2/
- Formato de origen: JSON.
- Los valores faltantes no deben interpretarse como ceros.

## Fuentes oficiales

- https://data.worldbank.org/
- https://datahelpdesk.worldbank.org/knowledgebase/topics/125589-developer-information