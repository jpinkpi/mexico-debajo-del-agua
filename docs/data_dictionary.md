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



#Estructura del repositorio 
mexico-debajo-del-agua/

    data/

    docs/

        data_dictionary.md Nuevo



    src/

        download_macro_wdi.py


    README.md

    requirements.txt

    .gitignore


## Indicadores macroeconómicos derivados

**Fuente primaria:** Banco Mundial — World Development Indicators (WDI).

**Procesamiento:** Elaboración propia mediante Python y Pandas.

**Script:** `src/analyze_macro_wdi.py`

**Archivo de salida:** `data/processed/macro_wdi_indicadores_derivados.csv`

**Cobertura temporal:** 1994–2025.

**Frecuencia:** Anual.

### Diccionario de variables derivadas

| Variable | Unidad | Método de cálculo | Interpretación económica |
|---|---|---|---|
| `pib_pc_indice_1994` | Índice (1994 = 100) | PIB real per cápita / PIB real per cápita de 1994 × 100 | Evolución relativa de la producción real por habitante. |
| `tipo_cambio_indice_1994` | Índice (1994 = 100) | Tipo de cambio / Tipo de cambio de 1994 × 100 | Evolución relativa del tipo de cambio nominal. |
| `ipc_indice_1994` | Índice (1994 = 100) | Producto acumulado de los factores anuales de inflación × 100 | Evolución acumulada del nivel general de precios. |
| `inflacion_acumulada_pct` | % | Índice IPC − 100 | Incremento acumulado de los precios respecto a 1994. |
| `crecimiento_pib_pc_pct` | % anual | Variación porcentual interanual del PIB real per cápita | Crecimiento económico real por habitante. |
| `variacion_tipo_cambio_pct` | % anual | Variación porcentual interanual del tipo de cambio | Depreciación o apreciación nominal del peso frente al dólar. |
| `variacion_desempleo_pp` | Puntos porcentuales | Tasa de desempleo actual − Tasa del año anterior | Cambio anual en la proporción de la fuerza laboral desempleada. |
| `pib_real_media_movil_5a_pct` | % | Media aritmética de las últimas cinco tasas anuales de crecimiento del PIB real | Tendencia retrospectiva del crecimiento económico a mediano plazo. |
| `desempleo_variacion_estimada_pp` | Puntos porcentuales | Intercepto + coeficiente × crecimiento del PIB real | Variación estimada del desempleo mediante la regresión de Okun. |

### Metodología estadística

#### Índices base 100

Se utiliza 1994 como periodo de referencia para normalizar las series y facilitar la comparación de su evolución relativa.

Un índice superior a 100 representa un incremento respecto al año base; uno inferior a 100 representa una disminución.

#### Inflación acumulada

Se calcula mediante capitalización compuesta de las tasas anuales de inflación a partir de 1995. Las tasas no se suman directamente.

#### Tasa de crecimiento anual compuesta (CAGR)

Representa la tasa anual constante equivalente al crecimiento acumulado de una variable durante un periodo determinado.

Se calcula utilizando el valor inicial, el valor final y el número de intervalos anuales.

#### Media móvil

Se emplea una ventana retrospectiva de cinco observaciones anuales para suavizar las fluctuaciones del crecimiento económico.

No constituye por sí misma una estimación del crecimiento potencial.

### Matriz de correlación de Pearson

**Archivo:** `outputs/tables/macro_wdi_correlaciones.csv`

La matriz mide la dirección e intensidad de las relaciones lineales entre los siguientes indicadores:

- Crecimiento del PIB real.
- Crecimiento del PIB real per cápita.
- Inflación anual.
- Variación del desempleo.
- Variación del tipo de cambio.
- Saldo de bienes y servicios como porcentaje del PIB.

Los coeficientes se encuentran entre −1 y 1. La correlación no implica causalidad.

### Modelo econométrico: Ley de Okun

**Archivo:** `outputs/tables/macro_wdi_okun.csv`

Se estima una regresión lineal simple mediante mínimos cuadrados ordinarios (MCO) para estudiar la relación entre el crecimiento del PIB real y la variación anual del desempleo.

| Variable | Unidad | Descripción |
|---|---|---|
| `intercepto` | Puntos porcentuales | Variación estimada del desempleo cuando el crecimiento del PIB es cero. |
| `coeficiente_pib` | pp por punto porcentual de crecimiento | Cambio estimado en la variación del desempleo asociado con un punto porcentual adicional de crecimiento del PIB real. |
| `r2` | Proporción (0–1) | Proporción de la variabilidad observada del cambio en el desempleo explicada por el modelo. |
| `observaciones` | Número entero | Cantidad de observaciones utilizadas en la estimación. |

### Tratamiento de valores faltantes

Los valores faltantes generados por las transformaciones matemáticas no representan errores de extracción.

- Las variaciones interanuales no están disponibles para 1994.
- La media móvil de cinco años comienza en 1998.
- La regresión de Okun utiliza observaciones completas del periodo 1995–2025.

Estos valores no deben sustituirse automáticamente por cero.

### Limitaciones metodológicas

- La frecuencia anual limita el número de observaciones disponibles.
- Las correlaciones no permiten establecer relaciones causales.
- La regresión de Okun tiene carácter exploratorio.
- No se realizan todavía pruebas de estacionariedad, autocorrelación, heterocedasticidad o significancia estadística.
- El PIB real per cápita no representa directamente el ingreso disponible, la distribución de la riqueza ni el bienestar de los hogares.
- La depreciación nominal del peso no equivale necesariamente a una pérdida proporcional de poder adquisitivo interno.
- La tasa de desempleo no captura completamente la informalidad, la precariedad laboral ni el subempleo.



## Indicadores de comercio internacional

**Fuente:** Banco Mundial — World Development Indicators (WDI).

**Cobertura geográfica:** México (MEX).

**Cobertura temporal:** 1994–2025.

**Frecuencia:** Anual.

**Script:** `src/download_trade_wdi.py`

**Archivo de salida:** `data/processed/mexico_trade_anual_1994_2025.csv`

| Variable | Código WDI | Unidad | Descripción |
|---|---|---|---|
| `exportaciones_usd_corrientes` | NE.EXP.GNFS.CD | USD corrientes | Valor nominal de las exportaciones de bienes y servicios. |
| `importaciones_usd_corrientes` | NE.IMP.GNFS.CD | USD corrientes | Valor nominal de las importaciones de bienes y servicios. |
| `exportaciones_usd_constantes_2015` | NE.EXP.GNFS.KD | USD constantes de 2015 | Valor real de las exportaciones de bienes y servicios. |
| `importaciones_usd_constantes_2015` | NE.IMP.GNFS.KD | USD constantes de 2015 | Valor real de las importaciones de bienes y servicios. |
| `exportaciones_pct_pib` | NE.EXP.GNFS.ZS | % del PIB | Exportaciones como proporción del producto interno bruto. |
| `importaciones_pct_pib` | NE.IMP.GNFS.ZS | % del PIB | Importaciones como proporción del producto interno bruto. |
| `crecimiento_exportaciones_pct` | NE.EXP.GNFS.KD.ZG | % anual | Tasa anual de crecimiento real de las exportaciones. |
| `crecimiento_importaciones_pct` | NE.IMP.GNFS.KD.ZG | % anual | Tasa anual de crecimiento real de las importaciones. |
| `apertura_comercial_pct_pib` | NE.TRD.GNFS.ZS | % del PIB | Suma de las exportaciones e importaciones de bienes y servicios respecto al PIB. |
| `ied_neta_recibida_pct_pib` | BX.KLT.DINV.WD.GD.ZS | % del PIB | Entradas netas de inversión extranjera directa respecto al PIB. |

### Consideraciones metodológicas

- Los valores corrientes incorporan cambios en precios y tipos de cambio.
- Los valores constantes permiten analizar la evolución real de los flujos comerciales.
- Los indicadores incluyen bienes y servicios, por lo que no equivalen exclusivamente a la balanza comercial de mercancías.
- La apertura comercial mide la intensidad del intercambio internacional respecto al tamaño de la economía.
- La inversión extranjera directa constituye un flujo de inversión y no un componente directo de la balanza comercial.
- Los valores faltantes deben conservarse como tales y no sustituirse automáticamente por cero.


## Indicadores comerciales derivados

**Script:** `src/analyze_trade_wdi.py`

**Fuente:** Elaboración propia con datos del Banco Mundial (WDI).

**Archivo:** `data/processed/trade_wdi_indicadores_derivados.csv`

| Variable | Unidad | Método de cálculo |
|---|---|---|
| `saldo_comercial_usd` | USD corrientes | Exportaciones menos importaciones. |
| `intercambio_comercial_usd` | USD corrientes | Exportaciones más importaciones. |
| `saldo_comercial_mmd_usd` | Miles de millones de USD | Saldo comercial dividido entre 10⁹. |
| `intercambio_comercial_mmd_usd` | Miles de millones de USD | Intercambio comercial dividido entre 10⁹. |
| `saldo_comercial_pct_pib` | % del PIB | Exportaciones respecto al PIB menos importaciones respecto al PIB. |
| `cobertura_comercial_pct` | % | Exportaciones divididas entre importaciones, multiplicadas por 100. |
| `saldo_comercial_relativo_pct` | % | Saldo comercial dividido entre intercambio comercial total, multiplicado por 100. |
| `exportaciones_reales_indice_1994` | Índice | Exportaciones reales normalizadas con base 1994 = 100. |
| `importaciones_reales_indice_1994` | Índice | Importaciones reales normalizadas con base 1994 = 100. |
| `crecimiento_exportaciones_nominales_pct` | % anual | Variación interanual de las exportaciones nominales. |
| `crecimiento_importaciones_nominales_pct` | % anual | Variación interanual de las importaciones nominales. |
| `crecimiento_exportaciones_mm5_pct` | % | Media móvil retrospectiva de cinco años del crecimiento real exportador. |
| `crecimiento_importaciones_mm5_pct` | % | Media móvil retrospectiva de cinco años del crecimiento real importador. |

### Archivos estadísticos complementarios

- `outputs/tables/trade_wdi_correlaciones.csv`: matriz de correlación de Pearson entre indicadores comerciales.
- `outputs/tables/trade_wdi_resumen.csv`: valores iniciales y finales, crecimiento acumulado y tasa anual compuesta de exportaciones e importaciones.

### Consideraciones metodológicas

Los indicadores comerciales incluyen bienes y servicios. Los valores nominales no deben confundirse con magnitudes reales ajustadas por precios.

La tasa de cobertura y el saldo comercial relativo permiten evaluar el equilibrio comercial independientemente de su magnitud monetaria.

Los valores faltantes generados por diferencias interanuales y medias móviles son consecuencia de las transformaciones matemáticas.

Los indicadores de apertura comercial representan flujos brutos y no miden directamente el valor agregado nacional incorporado a las exportaciones.

Las correlaciones entre indicadores comerciales tienen carácter exploratorio y no demuestran causalidad.