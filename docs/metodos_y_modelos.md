# Qué herramienta usamos para cada hallazgo, y por qué

*28-nov-2026 · Plan, secciones 8.B, 8.C, 8.E–8.H. Tablas: `outputs/tablas/` (prefijos `h_`, `integrada_`, `prediccion_`).
Revisión independiente: `docs/revision_metodos.md` (sus correcciones ya están aplicadas aquí).*

**Pregunta del artículo.** En los rollos que el MC4 envió al Skinpass en 2025, ¿cuánto de la condición con que llega el
rollo y de lo que el Skinpass tiene que corregir depende del producto, y cuánto de la dimensión y de la tanda? ¿Y cuáles
de los registros de calidad del MC4 y del Skinpass reflejan un problema real del rollo?

"Tanda" es la columna `Programa`: la del MC4 para la condición de llegada y la del Skinpass para la corrección y los
defectos. En las tablas, la tanda se mide dentro de un mismo producto y dimensión.

## Resumen

| Hallazgo | Pregunta concreta | Herramienta | ¿Es del módulo? |
|---|---|---|---|
| 1. De dónde vienen las diferencias | ¿Cuánto es del producto, de la dimensión y de la tanda? | Descomposición de la variación por niveles, comparada contra el azar | No (estadística) |
| 2. Si la condición de llegada se nota en el Skinpass | ¿Los rollos que llegan "mal" piden más corrección o tienen más defectos? | Regresión con efectos fijos; regresión logística como comprobación | Sí (logística) |
| 3. Qué etiquetas son una regla | ¿Esta etiqueta se reconstruye con una o dos columnas? | Árbol de decisión de profundidad 1 o 2 | Sí |
| 4. Si se puede anticipar la corrección | ¿Lo que se sabe antes predice mejor que una media sencilla? | Gradient boosting contra líneas base sencillas | Sí |

## 1. De dónde vienen las diferencias (descriptivo, principal)

- **Qué hace:** reparte las diferencias entre rollos en niveles (tipo de material, producto, dimensión, tanda). Luego
  revuelve los grupos al azar muchas veces para saber cuánto "explicaría" cada nivel por pura casualidad, y se queda con
  lo que sobra por encima de eso.
- **Por qué esta y no otra:** con grupos chicos cualquier agrupación parece explicar mucho. En la Entrega I la tanda
  "explicaba" 50.8 %, pero 27.1 % era azar. Sin esa corrección el resultado engaña.
- **Variables:** las cuatro que se conocen antes de procesar el rollo. Se probó también el orden contrario
  (dimensión antes que producto), porque la corona relativa depende del espesor; el producto baja un poco y la lectura
  no cambia.
- **Resultado** (puntos por encima del azar, con intervalo de 95 %):

| Qué se mide | Producto | Dimensión | Tanda |
|---|---|---|---|
| Corona relativa al llegar (43,208 rollos) | 11.5 (9.8 a 13.2) | 23.2 (20.1 a 26.3) | 23.7 (21.5 a 25.8), del MC4 |
| Cuña al llegar (43,208 rollos) | 10.6 (9.0 a 12.3) | 17.1 (15.3 a 18.9) | 24.1 (21.8 a 26.5), del MC4 |
| Mala condición de la Entrega I (44,272 rollos) | 8.1 (6.9 a 9.3) | 14.7 (13.3 a 16.0) | 22.7 (21.5 a 23.9), del MC4 |
| Corrección de bending (44,272 rollos) | 8.8 (7.0 a 10.6) | 4.0 (3.1 a 4.8) | 22.1 (20.5 a 23.6), del Skinpass |

- **Una excepción que hay que decir:** en la desviación de la temperatura de enrollado el producto sale con 77 puntos.
  Casi todo es **un solo producto** (TER | RF-Q8, 336 rollos), con objetivo de 200 °C y que se enrolla a unos 59 °C.
  *Post hoc y sin intervalo:* sin él, el producto baja a 14.6, la dimensión queda en 12.5 y la tanda en 22.9.
- **Qué afirmamos:** en la condición de llegada pesan más la dimensión y la tanda que el producto. En la corrección de
  bending pesa más la tanda (22.1) que el producto (8.8) y que la dimensión (4.0). **Qué no:** por qué pesa la tanda, ni
  qué pasaría con otra receta. La corrección se mide sobre la receta de hoy, que ya cambia con el producto.
- **Alternativas.** *Probada y descartada:* remuestreo con reemplazo para el intervalo (sesgaba el resultado; bitácora
  v1.2). *No probada:* modelo multinivel (Gelman y Hill, 2007); contesta lo mismo con más supuestos.

## 2. ¿La condición de llegada se nota en el Skinpass? (descriptivo, asociación)

- **Qué hace:** compara rollos del **mismo producto, dimensión y mes**, unos con el criterio (cuña, corona alta,
  temperatura fuera de tolerancia) y otros sin él. Los errores se calculan por tanda, porque los rollos de una tanda se
  parecen entre sí.
- **Por qué esas variables de ajuste:** son las que el diagrama del artículo señala como causa común de la condición de
  llegada y de la receta del Skinpass. Sin el mes, la comparación engaña: la mala condición y los registros de enrollado
  suben juntos al final del año.
- **Muchas comparaciones:** son 20 con los criterios de la Entrega I, corregidas con Benjamini–Hochberg. La regla para
  decir "se nota" se escribió antes de la corrida formal, pero después de una exploración que ya mostraba el resultado.
- **Regresión logística (pedida por el profesor):** para los defectos, que son sí o no, se repitió con regresión
  logística y se reporta la diferencia de probabilidad en puntos porcentuales. Las 8 comparaciones dan la **misma
  lectura** que el modelo lineal: ningún efecto distinguible de cero. Tres límites:
  - En 3 de las 8 cambia el signo; los dos modelos solo coinciden en que no se distingue de cero.
  - La logística ajusta más grueso: producto (los de 300 rollos o más; 26 % de los rollos cae en "otro"), dimensión,
    mes y tipo, sumados y no combinados.
  - El defecto físico es raro (1.4 %); el intervalo no descarta cambios grandes en proporción.
- **Por qué el modelo lineal es el principal:** con defectos raros y muchos grupos se comporta mejor (Timoneda, 2021), y
  permite un grupo por cada combinación de producto, dimensión y mes.
- **Qué afirmamos:**
  - No detectamos que cuña, corona alta o temperatura fuera de tolerancia cambien los defectos.
  - La corona sí va con más corrección de bending, pero solo en la medición continua: 3.6 kN por punto de corona (1.3 a
    6.0; `integrada_continuas.csv`). Con el criterio de "corona alta" son 14.9 kN (2.8 a 27.0), y **no** pasa la regla.
- **Qué no:** que no exista efecto, ni que una cosa cause la otra.
- **Alternativas no probadas:** logística condicional y emparejamiento de rollos parecidos.

## 3. ¿Qué etiquetas son una regla? (auditoría, secundaria)

- **Qué hace:** un árbol de decisión de profundidad 1 o 2 intenta adivinar la etiqueta con una o dos columnas. Se
  evalúa en tandas que no vio. Si acierta casi siempre, la etiqueta es esa regla y no agrega información.
- **Por qué un árbol tan chico:** un modelo grande puede reconstruir casi cualquier cosa. Solo un árbol de una o dos
  preguntas demuestra que la regla es simple (Kaufman et al., 2012).
- **Métricas:** precisión y exhaustividad de la clase que interesa. La exactitud engaña: en el defecto de peso, decir
  siempre "no" ya acierta 99 %.
- **Criterio fijado antes:** es una regla si precisión y exhaustividad son de 0.95 o más. Los veredictos no cambian sin
  balancear las clases ni con profundidad 3; las cifras exactas sí cambian un poco.

| Etiqueta | Columnas que usa el árbol | Precisión | Exhaustividad | ¿Es una regla? |
|---|---|---|---|---|
| Dictamen RETENIDO del MC4 | Cuántos defectos tiene el rollo | 0.72 | 0.65 | No |
| Dictamen RETENIDO del MC4 (*post hoc*) | Cuántos de sus defectos dicen RETENIDO | 0.998 | 0.999 | **Sí** |
| RETENIDO en el Skinpass | Retenido en el MC4, trae defecto del MC4, cuántos defectos tiene | 0.34 | 1.00 | No |
| RETENIDO en el Skinpass (*post hoc*) | Cuántos de sus defectos dicen RETENIDO | 1.00 | 1.00 | **Sí** |
| Defecto PESO (+) | Peso contra su máximo | 0.98 | 1.00 | **Sí** |
| Defecto PESO (−) | Peso contra su mínimo | 0.98 | 1.00 | **Sí** |
| Defecto ESPESOR (+/−) | Espesor contra mínimo y máximo | 0.89 | 0.68 | No |
| Defecto ANCHO (+/−) | Ancho contra mínimo y máximo | 0.40 | 0.71 | No |
| Defecto TEMP. DE ENROLLADO (+/−) | Temperatura contra mínimo y máximo | 0.23 | 0.43 | No |
| Defecto TEMP. DE ACABADO (+/−) | Temperatura contra mínimo y máximo | 0.62 | 0.63 | No |
| Registro TENSIÓN DE ENROLLADO | Día del año y espesor | 0.18 | 1.00 | No (pero ninguno antes del 19-sep) |

- **Dictamen y "retenido":** se obtienen con una sola pregunta: ¿alguno de los defectos del rollo dice RETENIDO? Es la
  misma decisión guardada en otra columna, así que la etiqueta del rollo no agrega nada. Esto es *post hoc*: la versión
  que registramos antes ("cuántos defectos tiene") falló, porque 95.5 % de estos rollos tiene algún defecto del MC4.
- **Peso:** son una regla de tolerancia. Escrita a mano (peso mayor que su máximo) da lo mismo: 0.98 y 1.00.
- **Espesor, ancho y temperatura:** no se reconstruyen con el valor por rollo, ni con ninguna otra columna por rollo
  (la revisión independiente probó todas, con árboles hasta de profundidad 5). El de espesor está en 70 % de los rollos,
  es siempre automático, y 77 % de sus registros dice estar en la punta o en la cola. El espesor promedio del rollo sale
  de tolerancia en solo 30 rollos.
- **Qué afirmamos:** el dictamen y el "retenido" repiten otra columna; los defectos de peso son una regla; los de
  espesor, ancho y temperatura no se pueden comprobar con los datos por rollo, y el de espesor es tan frecuente que no
  distingue un rollo de otro. **Qué no:** que esos defectos sean ruido, ni que el rollo esté bien.
- **Alternativas.** *Probada en la Entrega I:* la regla escrita a mano. *Descartados por diseño:* árboles profundos y
  bosques aleatorios como herramienta principal.

## 4. ¿Se puede anticipar la corrección? (predictivo, complemento)

- **Qué hace:** gradient boosting (muchos árboles pequeños; cada uno corrige el error del anterior) contra referencias
  sencillas: la media global, la media del producto y la media de producto × dimensión.
- **Validación:** en tandas del Skinpass que el modelo no vio (5 particiones) y en meses posteriores (una sola
  partición). Mezclar rollos de una misma tanda infla el resultado.
- **Métrica:** error medio en kN, porque la corrección es un número y no un sí o no. Por eso no aplican las métricas de
  clases desbalanceadas; esas se usan en los árboles del punto 3.
- **Resultado:**
  - **Con el criterio fijado antes** (contra la media de producto × dimensión), el modelo con todas las variables baja
    el error 4.2 kN por tanda y 2.1 kN por fechas, y cumple.
  - **Esa referencia resultó débil** (*post hoc*): la media del producto es mejor. Con solo lo que viene del MC4 (corona
    y temperaturas, más producto y dimensión), el modelo pierde contra ella 0.8 kN por tanda y 2.6 kN por fechas.
  - **Lo que agrega el MC4** al modelo base: 0.3 kN por tanda; por fechas lo empeora 0.6 kN.
  - **El modelo con todas las variables** incluye rodillos y consignas del Skinpass. Contra la media del producto gana
    1.5 kN por tanda y pierde 2.0 kN por fechas.
  - **Restar la mediana del producto** deja la corrección en 123.8 kN; usar el modelo, en 130.9 kN.
- **Qué afirmamos:** el MC4 casi no anticipa la corrección, y un modelo complejo no supera con claridad a una media
  sencilla. La importancia de variables dice qué usa el modelo, no qué efecto tiene cambiar algo (Shmueli, 2010).
- **Alternativas.**
  - *Probadas:* boosting con pérdida absoluta; regresión sobre el preset reconstruido; una fórmula lineal con las
    variables de Schneeweis et al. (2020).
  - *Probados y cuestionados como entrada:* rodillos del Skinpass (empeoran el error) y consignas de tensión (no se
    sabe si se conocen antes del rollo).
  - *No probados:* bosque aleatorio y redes neuronales. Con resúmenes por rollo, y si el boosting no supera a la media
    del producto, un modelo más complejo no se justifica.

## El criterio de las dos frases

| Hallazgo | Explicación para un ingeniero de proceso |
|---|---|
| 1 | Al llegar, los rollos se parecen más por su dimensión y por la tanda del MC4 que por su producto. En lo que el Skinpass corrige, lo que más pesa es la tanda del Skinpass. |
| 2 | Comparando rollos iguales en producto, dimensión y mes, no se detecta que los que llegan con cuña o fuera de temperatura tengan más defectos en el Skinpass. La corona va con un poco más de corrección. |
| 3 | El dictamen del rollo se obtiene preguntando si alguno de sus defectos dice RETENIDO: es la misma decisión en otra columna. Los defectos de peso son una regla de tolerancia. |
| 4 | Saber cómo salió el rollo del MC4 casi no ayuda a adivinar cuánto va a corregir el Skinpass. La media del producto dice casi lo mismo. |
