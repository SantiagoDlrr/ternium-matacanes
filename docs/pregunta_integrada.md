# Pregunta integrada: ¿lo que se sabe del rollo al salir del MC4 explica lo que pasa en el Skinpass?

*27-nov-2026 · Plan, sección 8.G (bitácora v2.1). Código: `src/pregunta_integrada.py` y `notebooks/12_pregunta_integrada.ipynb`.
Tablas: `outputs/tablas/integrada_*`. Revisión independiente: `docs/revision_pregunta_integrada.md` (sus correcciones ya
están aplicadas aquí). Se escribió antes de que esta pregunta se adoptara para el artículo (28-nov-2026); el artículo
final está en `articulo/` y el resumen de métodos en `docs/metodos_y_modelos.md`.*

## 1. La pregunta

> En los rollos que el MC4 de Pesquería envió al Skinpass en 2025, ¿lo que se sabe del rollo al salir del MC4
> (producto, dimensión, corona, cuña y temperatura) explica lo que pasa en el Skinpass, tanto la corrección de
> bending como los defectos?

Es la pregunta de la Entrega I llevada un paso adelante. Allá preguntamos de qué depende que un rollo salga del MC4 en
"mala condición". Aquí preguntamos si esa mala condición se nota después. Busca **explicar**, no predecir.

## 2. Qué hicimos

- **Población:** la misma del artículo: 44,272 rollos en 831 tandas (programas) del Skinpass. Las comparaciones usan
  42,643 rollos (41,556 cuando interviene la cuña o la corona), porque un rollo que es el único de su producto,
  dimensión y mes no tiene con quién compararse.
- **Lo que se compara:** los tres criterios de la Entrega I, sin cambiarlos: cuña mayor a 1 % del espesor (19.4 % de
  los rollos), corona alta para su espesor (8.1 %) y temperatura de enrollado fuera de tolerancia (2.1 %). "Mala
  condición" es cumplir alguno (25.1 %).
- **Contra qué:** la corrección de bending (Y y su magnitud |Y|), los defectos que anota el inspector en el Skinpass,
  los de enrollado y los rollos retenidos.
- **Cómo:** se comparan rollos del mismo producto, dimensión y mes, con el método del artículo. Son 20 comparaciones
  principales, corregidas por ser muchas (Benjamini–Hochberg).
- **Qué se fijó antes y qué después:** la regla para decir "se nota" se escribió en la bitácora antes de la corrida
  formal, pero **después de una exploración que ya mostraba que no se notaba**. Lo que se agregó después de ver los
  datos va marcado aquí como *post hoc* o *exploratorio*.

## 3. Resultados principales

**R1. No detectamos que la condición con que el rollo sale del MC4 cambie los defectos del Skinpass.** Ninguna de las 20
comparaciones pasó la regla. Para defectos de inspector (5.6 % de los rollos), en puntos porcentuales:

| Criterio de la Entrega I | Cambio en defectos de inspector | Intervalo de 95 % |
|---|---|---|
| Mala condición | −0.1 | −0.7 a +0.4 |
| Cuña | +0.1 | −0.5 a +0.8 |
| Corona alta | −1.0 | −2.1 a +0.0 |
| Temperatura fuera de tolerancia | +0.5 | −1.1 a +2.0 |

- El intervalo dice qué se puede descartar: que la mala condición suba los defectos más de 0.4 puntos. Para la cuña no
  se descartan aumentos de hasta 0.8 puntos, y para la temperatura de hasta 2.0.
- No cambia al mover los cortes de cuña y corona, como prometió la Entrega I.
- La única señal de la cuña aparece de septiembre a diciembre: +1.6 puntos en defectos de enrollado (0.3 a 2.8). No
  pasa la corrección por comparaciones múltiples.
- *Post hoc:* con el defecto físico limpio (ver E2) tampoco se detecta: mala condición −0.4 (−0.8 a +0.0).

**R2. La corona sí se asocia con la corrección de bending, pero poco** (familia secundaria, mediciones continuas). Cada
punto de corona relativa va con una corrección 4.0 kN más negativa (−6.8 a −1.3) y 3.6 kN más grande en magnitud (1.3 a
6.0). Con el criterio de la Entrega I, la corona alta va con 14.9 kN más de magnitud (2.8 a 27.0), pero **no pasa la
regla**. La curva es compatible con una recta; no podemos decir que solo importe la corona extrema. La cuña y las
temperaturas no se asocian con la corrección.

**R3. La tanda pesa más que el producto.** Puntos de las diferencias entre rollos por encima del azar:

| Qué se mide | Producto | Dimensión | Tanda (programa) |
|---|---|---|---|
| Corrección de bending Y (artículo) | 8.8 (7.0 a 10.6) | 4.0 (3.1 a 4.8) | 22.1 (20.5 a 23.6) |
| Magnitud \|Y\| (la misma medición, sin signo) | 7.3 (5.5 a 9.2) | 3.0 (2.1 a 3.8) | 20.9 (19.4 a 22.5) |
| Defecto de inspector | 10.7 (7.8 a 13.5) | 6.7 (4.8 a 8.6) | 26.6 (24.5 a 28.7) |
| Defecto de enrollado | 12.2 (9.3 a 15.2) | 8.0 (5.8 a 10.1) | 29.1 (26.6 a 31.7) |
| Defecto físico de inspector (*post hoc*) | 0.3 (−0.3 a 0.9) | 1.6 (0.3 a 3.0) | 11.6 (8.2 a 15.1) |

- Las filas de defecto de inspector y de enrollado están infladas por el periodo (ver E1).
- El producto solo desaparece en el defecto físico, que es *post hoc*.
- Agrupar por día en lugar de por tanda da casi lo mismo: se lee como "tanda o periodo".
- En la Entrega I, con otra población y con la tanda del MC4, la tanda aportaba unos 24 puntos y producto y dimensión
  juntos unos 21: pesaban casi igual.

## 4. Hallazgos extra

**E1. El "defecto" más común del Skinpass es el registro de una comprobación de enrollado que empezó en septiembre**
(*exploratorio*).
- En toda la tabla del Skinpass hay 2,909 registros de "tensión de enrollado". Ninguno es anterior al 19 de
  septiembre; 63 son de septiembre y 2,846 de octubre a diciembre.
- 2,907 de esos 2,909 registros llevan calidad ACEPTADO.
- Las notas son del tipo "NO SE CORRE MARCA DE ENROLLADO", "NO SE REAPRETÓ EL ROLLO" o "SE CORRE MARCA DE ENROLLADO".
  La mayoría de las de septiembre empieza con la palabra "PRUEBA".
- En la población analizada son 1,727 rollos con comprobación. En 340 (20 %) la nota dice que la marca **sí** se corre.
- Por eso 72 % de los defectos de inspector del año cae en octubre–diciembre, donde está 20 % de los rollos.
- Que sea una comprobación y lo que significa "se corre la marca" es **interpretación nuestra**; hay que confirmarlo.

**E2. Sin esos registros, los defectos físicos son pocos y estables** (*post hoc*). Son 613 rollos (1.4 %), entre 0.8 %
y 1.9 % cada mes, sin salto en octubre.

**E3. La comprobación se aplicó sobre todo a lámina delgada** (*exploratorio*). De octubre a diciembre tiene registro
78 % de los rollos de 1.5 mm o menos y 6 % de los de 4 a 6 mm. Entre productos con 100 rollos o más va de 0 % a 87 %.

**E4. Cuando la comprobación sale mal, la cuña apunta en la dirección que espera la literatura, sin ser concluyente**
(*exploratorio*). Entre los rollos comprobados, la marca se corre en 27.5 % de los que tienen cuña y en 14.8 % del
resto. Dentro del mismo producto, dimensión y mes la diferencia es +5.6 puntos (−1.4 a +12.6), con 1,596 rollos. Con la
corona alta va al revés: 11.2 % contra 20.6 %.

**E5. "Retenido en el Skinpass" casi no dice nada del Skinpass.** De los 3,413 rollos retenidos ahí, 68 % ya venía
retenido del MC4 y 55 % trae un defecto con origen en el MC4; solo 17 % tiene un defecto de inspector del Skinpass.
Hasta el control negativo (inclusiones del acero, que no deberían influir) se asocia con quedar retenido: +1.8 puntos
(0.5 a 3.2). La asociación temperatura fuera de tolerancia → retenido es de +4.2 puntos (1.3 a 7.0; no pasa la regla).
Baja a 3.7 al tomar en cuenta el dictamen del MC4 y a 2.2 al tomar en cuenta si el rollo trae un defecto del MC4.

**E6. Por qué la comparación directa engaña.** Sin comparar dentro del mismo mes, los rollos en mala condición parecen
tener casi el doble de defectos de inspector (8.7 % contra 4.6 %). Pasa porque las dos cosas suben al final del año: la
mala condición va de 16 % en junio a 39 % en noviembre, y la comprobación de enrollado empieza en septiembre.

**E7. Corregir más con el bending no va con más defectos.** Por cada 100 kN de corrección, +0.1 puntos de defecto de
inspector (−0.0 a +0.2). La corrección tampoco cambió en octubre.

## 5. Decisiones y su respaldo

Las citas textuales y las páginas están en `docs/literatura_pregunta_integrada.md` y en `docs/literatura_bending.md`
(sección 5). La revisión independiente cotejó 17 citas de las fuentes nuevas palabra por palabra. Todas quedan
pendientes de revisión humana.

| Decisión | Fuente | Respaldo |
|---|---|---|
| Esperar que cuña y mala planeza causen problemas en el Skinpass | Aoe et al. 2021, pp. 1168 y 1174; Charlier et al. 2002, pp. 38 y 41 | Directo (desvío lateral y mal enrollado) |
| Esperar que la corona cause defectos de enrollado | — | **Sin respaldo** |
| Temperatura de enrollado | Yoshida 1984, p. 212; Xue y Fei 2024 | Indirecto |
| Los defectos de enrollado se explican por la línea (tensión, fricción, mandril) | Dai et al. 2024, pp. 1037 y 1045; Charlier et al. 2002, pp. 18 y 38 | Indirecto |
| Usar lo que anota el inspector y no etiquetas automáticas | Kaufman et al. 2012 | Indirecto |
| Cuidado: el inspector se equivoca, sobre todo dejando pasar defectos | See 2012, pp. 15, 16 y 28 | Directo, y juega en contra |
| La tanda importa por el estado de los rodillos | Yamaguchi et al. 2016, pp. 2243 y 2249; Schlang et al. 1999, p. 3 | Indirecto |
| Que la tanda pese más que el producto | — | **Sin respaldo**: es un hallazgo de nuestros datos |
| Reportar un "no se detecta" con su intervalo | Lakens 2017 (copia del autor, pp. 2–6) | Directo |
| Modelo lineal con efectos fijos para un defecto raro | Timoneda 2021, pp. 1 y 11; Beck 2018 (preimpreso), p. 2 | Directo, con advertencia |
| Mover los cortes de cuña y corona | Steegen et al. 2016 | Directo en el método (sin PDF) |
| Cortes de 1 % y del 10 % más alto | — | **Decisión del equipo sin respaldo** (Entrega I) |

## 6. Qué no sabemos

- **Un "no se detecta" no prueba que no exista** (Lakens 2017). No fijamos de antemano qué tamaño de efecto sería
  importante; por eso solo decimos qué tamaños quedan descartados (R1).
- **La literatura sí esperaría algún efecto de la cuña** (Aoe 2021; Charlier 2002). Dos razones posibles de que no se
  detecte: la línea lo corrige con tensión (Aoe 2021, p. 1174), o el inspector deja pasar defectos (See 2012) y eso
  esconde efectos chicos. E4 apunta en esa dirección, sin alcanzar a mostrarlo.
- **No hay medición de planeza de salida.** Los defectos de forma son 86 rollos.
- **El modelo lineal también cuenta las celdas sin ningún defecto** (Beck 2018). Solo 853 de 6,137 celdas tienen algún
  defecto de inspector. *Post hoc:* repetido solo con esas celdas, tampoco aparece ningún efecto positivo.
- **Qué pasa dentro de la tanda.** Sabemos que pesa, no por qué.
- **Un identificador de programa dura 342 días** (961 rollos). Por eso la separación por periodo no es perfecta: la
  alternativa "ene–ago" incluye 297 rollos de septiembre a diciembre.

## 7. Sugerencias

1. **Revisar el indicador "defecto de inspector" del artículo (5.6 %).** Incluye los registros de E1. Cambiar el
   texto requiere aprobación del equipo.
2. **Agregar al artículo la tabla de R3**, con la advertencia sobre las filas infladas por el periodo.
3. **Preguntar a Ternium qué empezó el 19 de septiembre de 2025** en la revisión del enrollado, y qué significa que
   "se corra la marca".
4. **Si Ternium confirma lo anterior, estudiar el resultado de esa comprobación** (E4). Es la medición más directa de
   un problema de enrollado que hay en los datos.
5. **Decir con cuidado qué mediciones del MC4 se notan después:** la corona, un poco, en la corrección de bending; para
   la cuña y la temperatura no se detecta efecto en los defectos, con los márgenes de R1.
6. **Conservar la regla de los últimos rollos de la tanda** como la parte práctica, si el equipo la quiere.
