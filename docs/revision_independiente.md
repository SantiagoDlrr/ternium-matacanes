# Revisión independiente · Predicción v2 (notebook 11, bitácora v2.0)

Fecha: 27-nov-2026. Revisor externo al análisis. Todo se hizo en local, con `outputs/cache/pred_v2.parquet` y
`outputs/cache/skp_crudo.parquet`. No se modificó ningún archivo salvo este. Los scripts de comprobación están en el
scratchpad de la sesión, no en el repositorio.

**Resumen.** No encontré fuga de información clara: ninguna entrada es medida del rollo mismo, la partición no
divide programas y una partición más estricta por semana da lo mismo. El problema está en la **conclusión**. El
"éxito" (`exito: true`) depende de una referencia débil (media por producto × dimensión) y de comparar una media con
el MAE. Contra una mediana por producto, que ya está en la tabla de traducción, el modelo pierde por 7 kN. Con una
pérdida absoluta, las variables nuevas no agregan nada en la partición temporal. Casi toda la ganancia sale de una sola
consigna (tensión adelante), y no sabemos bien de dónde viene ese dato.

## Hallazgos

| # | Sev. | Hallazgo | Evidencia | Recomendación |
|---|---|---|---|---|
| 1 | **Alta** | La referencia del criterio es débil a propósito o no | `ref_producto` gana a `ref_producto_dimension` en las 6 particiones (MAE 132.4 contra 135.1 en la agrupada; 138.6 contra 142.7 en la temporal). Hay 1,416 celdas producto × dimensión, con mediana de 9 rollos, y el 50 % tiene menos de 10. La media de celda no se contrae. Contra la media por producto, el modelo mejora solo 1.5 kN en la agrupada (4 de 5 particiones; en la 5 pierde, 129.96 contra 129.72) y **empeora 2.0 kN en la temporal** (`veredicto.json`). Con la referencia por producto, los tres incisos del criterio fallan | El criterio se aplicó al pie de la letra (4.18 ≥ 3; 5/5; temporal +2.1), pero hay que reportar que el veredicto **depende de la referencia**. La conclusión honesta es "no supera a la receta por producto". No hay que cambiar el criterio después de ver los resultados: hay que escribir ambas lecturas |
| 2 | **Alta** | Métrica MAE contra predicciones de media | Y tiene cola negativa (mediana ≈ −45 kN). El modelo usa pérdida cuadrática y las referencias son medias, pero se evalúan con MAE. En `prediccion_v2_traduccion.csv`, la mediana por producto (123.8) le gana al modelo (130.9) en las 5 particiones. Comprobación propia: el mismo GBM con `loss="absolute_error"` da 121.4 (completo) y 122.9 (solo base) en la agrupada. En la temporal da 127.48 (completo) contra 127.40 (base) y 129.2 (mediana por producto) | Comparar siempre con la mediana por producto y con un GBM de pérdida absoluta. Lo que aportan de verdad el MC4 y las consignas es de unos 1.4 kN en la agrupada y **0 kN en la temporal**, por debajo del umbral de 3 kN |
| 3 | Media | La ganancia es una sola variable de origen incierto | Comprobación propia (GBM fijo, agrupada): base 133.5; + fuerza 133.2; + carga 133.1; + tensión atrás 133.2; **+ tensión adelante 130.6**; + todas las consignas 130.4. Con grupos por semana da lo mismo (130.5). El `Front Preset Tensión` coincide con la tensión **medida** (cociente mediano 0.999; 78 % a menos de 1 kN; r = 0.89). Cambia casi en cada rollo (52 valores por programa de 62 rollos) y cambia junto con el preset de bending en el 96 % de los cambios de bending. No hay documentación de cuándo se escribe ese campo. S7 ("se fijan como el preset") es un supuesto sin evidencia | Confirmar con planta, o con señales de alta frecuencia, que la consigna se escribe **antes** del rollo y no se actualiza con lo medido. Mientras no se confirme, presentar como resultado principal el conjunto sin consignas (MC4: 133.2 contra 132.4 de `ref_producto`, es decir, no predice) |
| 4 | Media | Consignas que son parte de la misma receta | En 97 % de los rollos consecutivos de un programa cambia alguna consigna. Si ninguna cambia, el bending cambia solo en el 3 %; si alguna cambia, en el 36 %. Las consignas y el preset salen del mismo evento de setup. Dentro de cada celda no reconstruyen el preset (r(preset, fuerza) = 0.06; R² de reconstrucción 0.18; la tabla de búsqueda acierta a ±10 kN solo en 14 %), así que **no hay regla oculta**. Pero sí son información "del mismo proceso" | Decir en el texto que las consignas no son datos del laminador en caliente, sino otras salidas del mismo setup del Skinpass. La pregunta original ("con datos del caliente") se responde con el bloque MC4, y la respuesta es negativa |
| 5 | Media | El filtro "¿es una regla?" es poco sensible por diseño | (c) Ajusta Y ~ preset reconstruido con las predicciones **en muestra** del GBM, que están sobreajustadas. La pendiente es −0.49; con predicciones fuera de pliegue es −0.18. (c) y (d) se comparan contra la ganancia del modelo sobre `ref_pd`, pero no incluyen el producto, así que les cuesta cruzar el umbral. La tabla (b') se calcula pero no entra en el criterio | Usar predicciones fuera de pliegue y "referencia + regla" contra la referencia. Lo comprobé: R² 0.033 contra 0.034, así que la conclusión "no es regla" se mantiene. Corregir el código o documentarlo como limitación |
| 6 | Media | La traducción y el valor están sobredimensionados en el tono | `valor_para_ternium.md` marca como "**Demostrado**" que recentrar reduce \|Y\|. Eso exige que el bending real no cambie al mover el preset, pero en los datos el real sigue al preset (pendiente 0.40; S1). Comprobación: con esa pendiente, la mediana por producto daría 124.8 en vez de 123.8. Es robusto en número, pero no causal. No se mide planeza de salida, y Charlier et al. (2002, p. 37) reportan que la planeza **empeoró** mientras bajaba el error del preset | Cambiar "Demostrado" por "estimado con datos históricos bajo un supuesto no verificable". No afirmar beneficio en planeza, defectos ni costo (la tabla ya lo marca como hipótesis, y está bien). El experimento propuesto es lo que lo cerraría |
| 7 | Baja | La agregación usa piezas posteriores del mismo rollo | `variables_skinpass` promedia las consignas sobre todas las piezas del rollo. En el 90 % de los rollos con varias piezas, la tensión atrás cambia entre piezas, y la fuerza nunca. Con la primera pieza se obtiene 130.26 contra 130.35 (sin efecto). `g[...].first()` toma el primer valor **no nulo** de cada columna, que puede venir de piezas distintas | Usar la primera pieza (lo único conocido antes de entrar) y `nth(0)` en vez de `first()` |
| 8 | Baja | Los rodillos funcionan como identidad o reloj | El diámetro y la corona cambian con cada rectificado, así que son casi un identificador del rodillo y del tiempo (prohibidos en v2.0). Empeoran el modelo (135.5 contra 133.2) | Sin efecto sobre la conclusión. Mencionarlo |
| 9 | Baja | El registro previo no es verificable | La bitácora v2.0 no está en git. Solo la fecha del archivo (plan 16:00, tablas desde 16:18) apoya que se escribió "antes". Las medianas de la traducción no estaban en el plan (se añadieron, y eso es bueno). "Nueva sección 8.F" no existe en el cuerpo del plan (S7 la cita) | Hacer commit del plan antes de las salidas, agregar la sección 8.F al cuerpo y marcar las medianas como análisis no planeado |
| 10 | Baja | La cifra de 0.8 kN de la bitácora | El umbral se justifica con "lo que agrega diferenciar por producto (0.8 kN)". En v2, producto contra global agrega 3.8 kN (media) o unos 3.5 kN (mediana) | Corregir la justificación del umbral. `valor_para_ternium.md` ya lo explica |

## Código: lo que comprobé y está bien

- `columnas()` impide entradas prohibidas. Ninguna variable del conjunto es real, medida o ID (`PROHIBIDAS`).
- `GroupKFold` es determinista: `evaluar_conjuntos`, `evaluar_principal` y `filtro_regla` usan los mismos pliegues,
  así que la comparación con `ref_producto` en el notebook es válida.
- `referencia()`: el respaldo celda → producto → global funciona. Para `["producto"]` no hay doble respaldo, y es correcto.
- Banderas `te_fuera`/`ta_fuera`: `np.select` con NaN da 0 y después se enmascara. Las cuentas son plausibles (877 y
  2,956 rollos por debajo del mínimo). Sin error.
- `Codificador`: las categorías con menos de 30 rollos y las no vistas van a un mismo código "otro". Ninguna supera
  255 (grado: 286 brutas, menos tras el filtro). Correcto.
- `carga_por_ancho` = consigna (kN) / ancho objetivo del MC4 (mm). Es correcta como cociente, pero redundante para
  árboles que ya tienen ambas variables.
- `traduccion()`: la alineación numpy − Series es posicional y correcta; las medianas son de entrenamiento. Sin error.
- `mes_prog` asigna cada programa a un solo lado de la partición temporal. Correcto.
- Búsqueda de hiperparámetros: GroupKFold(3) dentro del entrenamiento, sin tocar la prueba. Correcto.

## Citas (`docs/literatura_bending.md`)

Cotejé contra el texto de los PDF de `referencias/` las 27 citas textuales de Charlier, Ogasahara, Schneeweis,
Yoshida, Li, Hwang y Xue. **Todas aparecen literalmente**, y las páginas impresas coinciden (Charlier: página impresa
= página del PDF − 2). También coinciden Lenard (p. 291, 0.5–5 %; p. 299, Wiklund y Sandberg) y Li (Tabla 3, R² de
0.93–0.99). No pude verificar Schlang, Lee ni Bai (no hay PDF). Observaciones:

- **Media.** El veredicto dice que "el R² de ~7 % contra ~3 % es lo que la literatura haría esperar". Ninguna fuente da
  un R² esperado. Además, el 3 % es la referencia débil (hallazgo 1). Quitar esa frase o decir que es opinión del equipo.
- **Baja.** La "fórmula física" de `filtro_regla` se atribuye a Schneeweis et al. (2020, p. 133). Ellos describen un
  modelo de **preset** de bending (incluye desgaste y adaptación) y no una regresión lineal de Y. La adaptación es del
  equipo y conviene decirlo así. Charlier p. 32 ("too complex to be modelled") se refiere a la *ganancia* ΔΠ/ΔΒ; la
  paráfrasis es aceptable.
- **Baja.** Charlier p. 37 usa el bending *estable*; Y usa el promedio del rollo. Ya está advertido y está bien.

## Qué escribiría yo como conclusión

"Con datos del laminador en caliente (corona y temperaturas), la corrección de bending no se anticipa mejor que con
la receta por producto (diferencia < 1 kN en ambas validaciones). Añadir las consignas del propio Skinpass baja el
error 1–4 kN según la referencia, pero no en la partición temporal frente a la mediana por producto. Esa ganancia sale
casi toda de la tensión adelante, cuyo momento de registro no está documentado. El ajuste más útil y más simple es
recentrar el preset con la mediana histórica de Y por producto (|Y| de 134.6 a 123.8 kN en la validación por
programa). Es una estimación bajo el supuesto de que el lazo no compensa. No medimos la planeza, así que no se puede
afirmar ningún beneficio en calidad."
