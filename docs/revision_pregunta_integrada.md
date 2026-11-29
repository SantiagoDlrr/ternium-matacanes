# Revisión independiente de `docs/pregunta_integrada.md`

*27-nov-2026 · Hecha por un revisor que no hizo el análisis. Todo se corrió en local y no se modificó ningún otro archivo. Se cotejó el texto contra `src/pregunta_integrada.py`, el cuaderno 12, `outputs/tablas/integrada_*`, la bitácora v2.1 y los PDF descargados. Se reconstruyó la tabla analítica y se volvió a contar desde la tabla cruda del Skinpass.*

## Veredicto corto

El análisis está bien hecho y la regla fijada antes se aplicó al pie de la letra: ninguna de las 20 comparaciones pasa. Las cifras principales coinciden con las tablas. Lo que hay que corregir es la redacción: tres afirmaciones dicen más de lo que sostienen los datos (R3, la sugerencia 4 y "corona extrema" en R2), E1 mezcla registros con rollos y casi nada de lo agregado después está marcado como *post hoc*.

## Lo que se comprobó y está bien

- **Cifras.** §2, la tabla de R1, las cifras de R2, las filas 2 a 4 de R3, E2, E4, E6 y §6 coinciden con las tablas (las excepciones están abajo).
- **Regla.** La q más baja de la familia principal es 0.091 (temperatura → retenido). El conteo de robustez, rehecho aparte, coincide en las 20. Dos comparaciones llegan a 5 de 6 alternativas (corona alta → |Y| y temperatura → retenido) y quedan fuera solo por la q. `veredicto()`, Benjamini–Hochberg, el intervalo de Wilson y el código de `previo` y de rachas son correctos.
- **Umbrales.** `umbrales_corona.csv` viene del commit de la Entrega I (d8da0ce), sin cambios, y reproduce el p90 de aquella población. Los criterios son iguales a `src/condicion.py` en los rollos comunes; difieren 2 rollos por el redondeo del CSV a 3 decimales.
- **Datos.** `d_inspector` coincide rollo por rollo con el indicador del artículo, el defecto físico siempre es parte de él y no hay variantes de escritura en los nombres de defecto.
- **Citas.** 17 citas textuales (Aoe ×4, Lakens ×5, Timoneda ×3, Beck ×2, See ×3) aparecen palabra por palabra y en la página indicada: Aoe PDF 1 y 7 (pp. 1168 y 1174), Lakens PDF 2, 3, 5 y 6, Timoneda 1 y 11, Beck PDF 2 y 6, See 15, 16 y 28. Sin discrepancias de página.

## Hallazgos (severidad, evidencia, arreglo)

**A1 · alta · R3 dice más de lo que muestra su propia tabla.** "Lo que pesa es la tanda, no el producto, en todo lo que medimos" no se sostiene. (a) En la fila de la Entrega I, producto más dimensión (unos 21) pesa casi lo mismo que la tanda (unos 24); además "unos 21" no está en ninguna tabla: `docs/entrega1.md` (línea 316) da fracciones observadas de 8.5 % y 15.9 % y el exceso solo para el programa. Es otra población y otra tanda (la del MC4). (b) En Y, el producto vale 8.8 (7.0 a 10.6), que no es cero. (c) La tabla omite los dos resultados declarados antes: defecto de inspector (producto 10.7, dimensión 6.7, tanda 26.6) y de enrollado (12.2, 8.0, 29.1). El producto solo vale cerca de cero en el defecto físico, que es *post hoc*. (d) Y y |Y| son la misma medición: no son "cuatro mediciones". **Arreglo:** titular "La tanda pesa más que el producto; el producto solo desaparece en el defecto físico (post hoc)"; agregar la columna de dimensión y las filas de inspector y enrollado; marcar la fila de la Entrega I como no comparable y citar su fuente; en la sugerencia 2 quitar "cuatro mediciones".

**A2 · alta · "La cuña, no; la temperatura, no" (sugerencia 4) es más fuerte que la evidencia.** Los intervalos no descartan aumentos de hasta +0.8 puntos (cuña) y +2.0 puntos (temperatura) sobre una base de 5.6 %, es decir 14 % y 36 % más. En el defecto físico (base 1.4 %) no descartan +0.2 y +0.4 puntos. §6 solo cita el límite más favorable (+0.4, mala condición). Solo 930 rollos están fuera de tolerancia de temperatura. Además, unos 1,700 de los 2,482 rollos con "defecto de inspector" (69 %) solo tienen el registro de tensión, así que el resultado declarado antes mide sobre todo la comprobación. Y hay una señal de cuña que el texto no menciona: en sep–nov, cuña → enrollado +1.6 (0.3 a 2.8), sin corregir (q = 0.29). **Arreglo:** "no se detecta efecto de la cuña ni de la temperatura; no se pueden descartar aumentos de hasta +0.8 y +2.0 puntos sobre una base de 5.6 %", y dar en §6 los cuatro límites.

**M1 · media · R2: "el efecto está en la corona extrema; en el resto la curva es plana" no se sostiene.** Los deciles 2 a 9 cubren solo de −0.4 a +0.3 puntos de corona; con 3.6 kN por punto una recta predice unos 2 kN de diferencia, invisible con intervalos de ±6.5 kN. Comprobación propia: la pendiente en rollos sin corona alta es 5.7 (−1.0 a 12.3); con pendiente y bandera juntas, la pendiente queda en 3.2 (0.7 a 5.7) y el salto extra de la corona alta en +2.9 (−10.3 a 16.0). Además R2 sale de la familia secundaria (q = 0.04), sin robustez; con la regla fijada, corona alta → |Y| no pasa (q = 0.16). **Arreglo:** "la relación es compatible con una recta" y decir que R2 es de la familia secundaria.

**M2 · media · E1 mezcla registros con rollos y exagera "no un defecto".** Los 2,909 registros son de toda la tabla del Skinpass (2,501 rollos). En la población analizada son 1,727 rollos (62 en septiembre y 1,665 en oct–dic). El 99.9 % es la calidad del registro (2,907 de 2,909), no del rollo: 10.7 % de esos rollos figura retenido en el Skinpass. La interpretación de "comprobación" sí está bien respaldada: cero registros antes del 19 de septiembre, los demás defectos de inspector se aceptan entre 0 % y 46 %, y las notas apuntan los dos resultados posibles (53 % "no se corre", 27 % "no se reaprieta", 17 % "se corre"). Pero ese 17 % (490 registros, 340 rollos analizados) es un hallazgo positivo, no una nota vacía. La palabra "PRUEBA" aparece en 2.9 % de las notas (1.5 % en oct–dic). **Arreglo:** dar las dos unidades, cambiar "esos rollos quedan aceptados" por "esos registros llevan calidad ACEPTADO" y decir que 17 % reporta que la marca sí se corre.

**M3 · media · Lo agregado después casi no está marcado.** §2 promete marcar lo *post hoc*, pero solo lo está una fila de R3. Faltan: el defecto físico en R1 y en E2, E1 (salió del descriptivo ampliado tras la primera corrida), E3 (no está en la bitácora) y "solo con esas celdas" en §6. Las cifras de E1, E3 y E5 no están en ninguna tabla de `outputs/tablas`. **Arreglo:** poner "(post hoc)" en esos cinco lugares y guardar esas cifras en una tabla.

**M4 · media · "La regla se fijó antes de correr" omite un matiz que la bitácora sí declara.** La exploración anterior ya había mostrado el resultado nulo con el mismo modelo y las mismas 20 comparaciones (−0.12, +0.14, −0.67, +0.49). **Arreglo:** una frase en §2: "antes de la corrida formal, pero después de una exploración que ya mostraba un resultado parecido".

**M5 · media · El corte "septiembre–noviembre" no es eso.** `mes_prog >= 9` incluye diciembre (868 rollos) y `mes_prog <= 8` incluye 297 rollos procesados de septiembre a diciembre, porque un identificador de programa dura 342 días (961 rollos). **Arreglo:** cortar por `fecha_skp` o rotular "sep–dic", y revisar ese programa, que también cuenta como una sola tanda.

- **B1 · baja.** E4, "baja a la mitad": solo al ajustar por defecto con origen MC4 (2.2; 0.1 a 4.3). Con el dictamen del MC4 queda en 3.7 (0.8 a 6.6).
- **B2 · baja.** El texto da 44,272 rollos, pero las comparaciones usan 42,643 (41,556 para cuña y corona): `fe_ols` descarta las celdas de un solo rollo. Además 2,164 rollos analizados (4.9 %) no estaban en la población de la Entrega I. Decir ambas cosas.
- **B3 · baja · código.** En `criterios`, un rango de espesor sin umbral daría 0 en vez de vacío (hoy no hay casos). C3 pasa la alternativa (d) automáticamente porque los cortes no lo cambian. `veredicto()` exige las dos variantes de (d); la bitácora no lo dice, pero no cambia nada.
- **B4 · baja.** El defecto físico conserva unos 6 registros administrativos (falta de gráfica, material mal identificado y similares). No cambia nada.
- **B5 · baja.** La sugerencia 5 viene de la exploración, no de este análisis: decirlo. En §5, Aoe 2021 es una simulación y respalda directo solo el desvío lateral, no el mal enrollado.

## Cifras que no coinciden

| Dónde | Dice | Valor correcto |
|---|---|---|
| E1 | El salto empieza en la semana 39 | Semana 38: el primer registro es del 19 de septiembre (29 registros del 19 al 21). Los 63 de "enero a septiembre" son todos de septiembre |
| E1 | Antes de octubre, 63 % empieza con "PRUEBA" | 68 % (43 de 63) |
| E1 | "NO SE REAPRETÓ EL ROLLO" 22 % | 21 % (614 de 2,909) |
| E3 | 79 % y 7 % con registro | 78 % y 6 % con el registro de tensión (79 y 7 salen con cualquier defecto de inspector) |
| E3 | Por producto, de 0 % a 88 % | 0 % a 87 % con 100 rollos o más (90 % con 50, 75 % con 200): decir el mínimo |
| E5 | 8.5 % contra 4.6 % | 8.7 % contra 4.6 % |

## Comprobaciones propias (exploratorias, sin corregir por ser muchas)

- **Contar como defecto físico los registros "se corre la marca"** (945 rollos, 2.1 %): R1 no cambia. Mala condición −0.1 (−0.5 a +0.4); cuña +0.2 (−0.3 a +0.8). La definición *post hoc* es razonable y el resultado no depende de ella.
- **Solo rollos de la población de la Entrega I** (42,108): igual. Mala condición → inspector −0.15 (−0.71 a +0.40); → físico −0.39 (−0.78 a −0.01); corona alta → |Y| +15.8 (3.2 a 28.5).
- **Sep–nov por fecha real** (11,059 rollos): cuña → enrollado +1.8 (0.4 a 3.1); defecto físico, nada.
- **Dentro de los 1,727 rollos comprobados:** la marca se corre en 25.1 % de los de mala condición y en 15.6 % del resto. Dentro de la misma celda: cuña +5.6 puntos (−1.4 a +12.6). No es significativo, pero es la medición más directa del efecto de la cuña y no se analizó.
- **A quién se le aplicó la comprobación** (oct–dic): los criterios no lo predicen (cuña +0.5; −0.8 a +1.8).

## Sugerencia

Declarar en la bitácora y correr el análisis del resultado de la comprobación ("se corre" contra "no se corre") dentro de los rollos comprobados. Es lo único en los datos que mide directamente un efecto de enrollado.
