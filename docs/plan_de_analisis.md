# Plan de análisis · Entrega final

*Versión 1 · 25-nov-2026 · Borrador para revisión del equipo.*
*Este plan fija las reglas de diseño **antes** de correr la estimación principal (guía de la Entrega final, Parte 2, §3).
Cualquier cambio posterior se registra en la bitácora al final, con fecha y motivo.*
*Ya no es posible hacer consultas al Socio Formador: cada ambigüedad se resuelve con un **supuesto explícito**,
la evidencia que lo respalda y una prueba de sensibilidad que muestra cuánto depende el resultado de él (sección 14).*

> **Transparencia.** El 25-nov hicimos una exploración rápida de la unión MC4–Skinpass para decidir si la
> pregunta era viable (sección 13). Esas cifras **no** son resultados del artículo: los resultados se recalculan
> con este plan congelado, en los notebooks 07–10.

---

## 1. Pregunta, afirmación esperada y clase de contribución

**Pregunta.**

> En los rollos que el MC4 de Pesquería envió al Skinpass de Pesquería en 2025, ¿qué tanto depende la
> corrección de bending que aplica el Skinpass de lo que se sabe antes de procesarlo —su producto, su
> dimensión, el programa del Skinpass y la corona relativa con que sale del MC4—, y cuál de esas cosas pesa más?

**Relación con la Entrega I.** Conserva la estructura de la pregunta anterior ("¿qué tanto depende… de lo que se
sabe antes…, y cuál pesa más?"). Cambia el resultado: ya no es el índice compuesto de "mala condición" del MC4,
sino una medición del Skinpass. La corona relativa del MC4 pasa de ser parte del resultado a ser una de las
fuentes de variación. El acuñamiento sale de la pregunta (sección 5).

**Afirmación más fuerte que esperamos poder sostener** (peldaños 1 y 2 de la escalera):
"Observamos que la corrección de bending varía más entre programas del Skinpass que entre productos, y la corona
relativa de salida del MC4 se asocia con ella, ajustando por producto, dimensión y mes, con una magnitud pequeña."
No contiene "causa", "óptimo" ni "si se cambia".

**Clase de contribución.** Descriptiva para la decisión (descomposición de la variación) con una asociación
ajustada (corona → corrección) y un componente predictivo con encuadre honesto (sección 8.E).

**Lo que la pregunta NO puede afirmar.** Que un preset distinto mejore la calidad; que los productos respondan
distinto a la misma receta (interacción); que el programa influya por desgaste de rodillos (no hay registro).

---

## 2. Datos y unión

| Fuente | Contenido | Uso |
|---|---|---|
| `data_molino_prev/` | 24 archivos quincenales MC4_PSQ 2025, hoja `ResumenProduccion`, 149,734 rollos × 280 columnas | Condición de salida del MC4, producto, dimensión |
| `ResumenProduccionSKP/` | 12 archivos mensuales SKP_PSQ 2025, hoja `ResumenProduccion`, 58,786 registros × 208 columnas | Configuración y resultado del Skinpass |
| `skp_data/` | Señales de bending de 2026 (25 Hz) | **Fuera de alcance**: ningún rollo liga con 2025 (verificado: 0 coincidencias) |

**Llave.** `Material Entrada` (Skinpass) = `Material Salida` (MC4).

**Rollos divididos.** Un rollo del MC4 puede salir del Skinpass en varias piezas (`…PS100`, `…PS101`, …):
8,787 rollos. Las piezas comparten programa del Skinpass (solo 1 excepción). Reglas de agregación por rollo MC4:

- variables numéricas (bending, tensión, fuerza, elongación): **promedio ponderado por el peso de cada pieza**;
- banderas de defecto y dictamen: "alguna pieza";
- fecha del Skinpass: la de la primera pieza; programa del Skinpass: el de la primera pieza.

**Registros del Skinpass que no ligan** (1,687): reprocesos de piezas ya pasadas (`…PS…`) y rollos laminados en
diciembre de 2024. Se cuentan y se excluyen.

---

## 3. Población, unidad de análisis y grupos

**Criterios de inclusión** (en este orden; se reporta cuántos rollos quedan en cada paso):

| Paso | Criterio | Rollos (exploración) |
|---|---|---|
| 0 | Rollos MC4 2025 | 149,734 |
| 1 | `Ruta Teórica` contiene `SKP_PSQ`, **cualquier forma final** | 50,016 |
| 2 | Tiene registro en el Skinpass 2025 | 47,410 |
| 3 | `Fecha Inicio` MC4 < 2025-12-01 (censura de fin de año) | 44,313 |
| 4 | Con bending real y preset | 44,272 |
| 5 | Además con corona relativa válida (solo para la asociación 8.C) | 43,208 |

- **Los 2,428 rollos de "Otras" formas finales se incluyen.** Justificación: pasan por el Skinpass igual que los
  `*-SKP` (93.8 % CALIENTE-BOB, 95.3 % DECAPADO-BOB, 96.7 % FRIO-BOB, contra 94–95 % de los `*-SKP`).
- **Censura de diciembre.** Solo 74.5 % de los rollos MC4 de diciembre aparece en el Skinpass 2025; el resto se
  procesó en enero de 2026 (desfase mediano MC4 → Skinpass: 125 h). Por eso el corte en el paso 3.
- **Comprobación de exclusión** (guía, Fenómeno 6): para cada paso se compara la distribución de producto,
  espesor y corona relativa entre incluidos y excluidos.

**Unidad.** El rollo del MC4. Se reporta siempre el número de rollos **y** el de programas.

**Grupos de dependencia.** Programa del Skinpass (principal: ~831 programas, mediana ~62 rollos); alternativos:
programa del MC4, día y semana del Skinpass.

**Producto.** `Norma | Grado` (Entrega I). **Dimensión.** Rango de espesor objetivo × rango de ancho objetivo
(especificación del pedido, no valores medidos). **Tipo de material.** Tercer campo de `Forma Final`
(CALIENTE, DECAPADO, FRIO).

---

## 4. Resultado

**Resultado principal.** Corrección de bending:

  `Y = Bending Prom. Real [kN] − Preset Bending` (kN, ponderado por pieza)

Es lo que el lazo de control del Skinpass ajustó más allá de lo que fijó la receta. Si el preset anticipara el
bending que el rollo necesita, Y sería cero. Supone que `Preset Bending` está en kN, como el valor real (supuesto S1), y que un preset de 0 significa
"sin preset" (S2; 11 % de los registros, 20 % en modo Fuerza). Ver sección 14.

**Indicadores secundarios** (guía, Parte 2, §4):

1. Bending real promedio (kN).
2. % de rollos con algún defecto registrado **por inspector** en el Skinpass (`Registro Automatico = 0`; 6.6 %).
3. % de rollos RETENIDO en el Skinpass (8.3 %). Se reporta como indicador, no como resultado: solo hay
   retenidos cuando hay defecto (0.0 % sin defecto) y sus causas principales son reglas de espesor y peso.
4. Elongación lograda (%), en rollos en modo Elongación.

**Etiquetas descartadas como resultado** (Fenómeno 1, extendido al Skinpass): `ESPESOR (+/-)` del Skinpass
(regla automática sobre el diámetro interior/exterior del rollo: "Incumple en diam interno"); dictamen y
resolución de ambos molinos.

---

## 5. Fuentes de variación y variables

**Conocidas antes de procesar el rollo en el Skinpass:** tipo de material, producto, dimensión, mes, programa del
Skinpass y la condición de salida del MC4.

**Exposición principal.** Corona relativa de salida del MC4: `Corona Salida / (Espesor × 1000) × 100` (% del
espesor; corona en µm, supuesto S6), **continua, sin cortes convencionales**.

**Exposición secundaria.** Desviación de la temperatura de enrollado: real − objetivo (°C).

**Acuñamiento: fuera de la pregunta.** Ternium indicó que no es prioritario (Anexo B, R1) y en la exploración no
mostró relación consistente con el bending ni con los defectos del Skinpass (|t| entre 1.2 y 2.3). Se conserva solo
como comprobación de robustez (R7).

**Tabla de variables y papeles**

| Variable | Papel en el diagrama | ¿Entra al ajuste? | Por qué |
|---|---|---|---|
| Producto, dimensión | Confusor (el pedido fija la corona del MC4 y la receta del Skinpass) | Sí | Abre el camino pedido → corona y pedido → preset |
| Mes | Confusor (mezcla de pedidos, estado de medidores) | Sí | La corona y la condición cambian durante el año |
| Programa del Skinpass | Fuente de variación de Y; no causa la corona | Solo en sensibilidad | Mejora precisión; no es confusor de corona → Y |
| Corona relativa MC4 | Exposición | — | Pregunta |
| Desv. temp. enrollado | Exposición secundaria | — | Pregunta |
| Preset Bending | Componente de Y | **No** | Y = real − preset; usarlo como explicativa crea acoplamiento mecánico |
| Fuerza, tensión, elongación reales del Skinpass | Respuestas simultáneas / mediadores | **No** | Se generan en el mismo proceso que Y |
| Dictamen, defectos, resolución, calidad sugerida (MC4 y Skinpass) | Posteriores al resultado | **No** | Etiquetas derivadas (Fenómeno 1) |
| Inclusiones (MC4) | Control negativo | No (solo V1) | Origen en el acero, aguas arriba |
| Acuñamiento | Comprobación | Solo R7 | Sección 5 |

---

## 6. Diagrama causal (cambios respecto a la Entrega I)

Se **agregan**: (1) nodo **periodo** (fecha), con flechas a mezcla de pedidos, programas y estado de medidores;
(2) **programa del Skinpass** (rodillos, operador, campaña), con flechas a preset y a bending real;
(3) **preset → bending real**, dentro de un **lazo cerrado** con el medidor de planeza del Skinpass (no observado);
(4) **planeza de entrada** (no observada) entre corona del MC4 y bending real; (5) **rodillo de trabajo del
Skinpass** (observado en `Rodillo de Trabajo`: 35 rodillos, cada uno en ~28 programas), como parte del programa.

Se **corrige**: el Skinpass va **antes** del decapado (`MC4 → SKP → DEC3`, en las rutas), no después.

Conjunto de ajuste para corona → Y: {producto, dimensión, mes}. Variables no observadas que quedan:
planeza de entrada, estado de rodillos (MC4 y Skinpass), decisiones del operador (sección 10).

---

## 7. Diagnóstico de soporte (se reporta antes de cualquier estimación)

Por producto: rollos, programas del Skinpass, meses, celdas producto × dimensión × mes con ≥ 5 rollos,
rango y desviación de la corona relativa dentro de celda, y % con preset = 0. Productos sin variación de corona
dentro de celda salen de la asociación con una nota.

---

## 8. Análisis

**A. Soporte** (sección 7).

**B. Principal descriptivo.** Descomposición anidada de Y: tipo → producto → dimensión → programa del Skinpass →
rollo (`src/estadistica.descomposicion_anidada`). Para cada nivel, línea base por permutación (100 repeticiones,
`SEMILLA = 20251115`). Se reporta la fracción **por encima del azar**, con intervalo por bootstrap agrupado por
programa del Skinpass (200 réplicas). Se repite con el programa antes del producto para mostrar cuánto depende
del orden.

**C. Principal de asociación.** Regresión lineal con efectos fijos de celda (producto × dimensión × mes):
`Y ~ corona_rel + desv_temp_enrollado`, errores agrupados por programa del Skinpass (Cameron y Miller, 2015).
Se reporta el efecto en kN por punto de corona relativa y por una desviación estándar, con IC 95 %, y la curva
por deciles de corona (dentro de celda). Se reporta también la R² parcial de la corona.

**D. Heterogeneidad.** La misma pendiente por producto (productos con ≥ 300 rollos), **todas** en una sola
figura con IC; FDR de Benjamini–Hochberg; nota explícita de la maldición del ganador (Smith y Winkler, 2006).
Tabla completa en `outputs/tablas/contrastes_completos.csv`.

**E. Predictivo ("permite anticipar").** ¿La información previa al Skinpass anticipa Y?

Se usa **un solo modelo de aprendizaje automático**, comparado contra una línea base sencilla, como pide la guía
(Parte 2, §3: "siempre comparados contra una línea base sencilla… bajo la misma validación temporal y agrupada").
La línea base no es un segundo modelo: es la referencia que dice si el modelo aporta algo.

| | Qué es | Variables |
|---|---|---|
| Línea base | Media de Y por producto × dimensión en los datos de entrenamiento (lo que haría una receta por producto) | Producto, dimensión |
| Modelo | Gradient boosting (`HistGradientBoostingRegressor`, semilla fija) | Producto, dimensión, tipo de material, mes, corona relativa, desv. temp. enrollado, espesor y ancho objetivo, temp. enrollado objetivo |

Validación: `GroupKFold` (k = 5) por programa del Skinpass, para que ningún programa quede dividido entre
entrenamiento y prueba, **y** una partición temporal (entrenar ene–ago, evaluar sep–nov). Métricas: MAE y RMSE
(kN) y R² fuera de muestra, con su variación entre pliegues, siempre junto a la línea base. Se reporta también
un `KFold` aleatorio, solo para mostrar cuánto infla el desempeño mezclar rollos del mismo programa.
El preset **no** entra como variable (es componente de Y). La importancia de variables se describe como "lo que
usa el modelo para predecir", nunca como efecto (Shmueli, 2010). Hiperparámetros: búsqueda pequeña dentro de
los pliegues de entrenamiento. **Criterio:** si el modelo no mejora claramente a la línea base, se reporta como
resultado: la información previa al Skinpass, incluida la corona del MC4, no anticipa la corrección de bending
mejor que el producto.

La regresión de 8.C no es un modelo predictivo: es la estimación de la asociación, con su intervalo.

**F. Predicción v2 (27-nov-2026).** Agrega temperatura de acabado, rodillos del Skinpass y consignas de fuerza y tensión,
y un filtro previo de "¿es una regla?". Las entradas, las referencias, la validación y los criterios están en la bitácora
(entrada v2.0, escrita antes de correr). El código está en `src/prediccion_v2.py` y el notebook en `notebooks/11_prediccion_v2.ipynb`.

## 9. Anclajes de validación y criterios de refutación

| # | Anclaje | Qué refutaría la conclusión |
|---|---|---|
| V1 | Control negativo: inclusiones del MC4 (origen proveedor) → Y | Asociación con IC que excluye 0 y magnitud comparable a la de la corona |
| V2 | Consistencia física: signo de corona → Y (más corona de entrada → bending más negativo; a confirmar con Lenard, 2014, cap. 12 y Ginzburg y Ballas, 2000) | Signo positivo con IC que excluye 0, o magnitud físicamente implausible |
| V3 | Robustez (multiverso; Steegen et al., 2016): R1–R7 abajo, mostradas juntas | La pendiente cambia de signo, o el orden programa > producto se invierte |
| V4 | Programa vs. periodo: sustituir programa del Skinpass por día y por semana | No refuta; si dan lo mismo, se escribe "programa/periodo" |

**Alternativas de robustez.** R1 umbral de corona imposible (L1 actual; p0.5–p99.5; > 600 µm). R2 definición de
producto (Norma; Norma | Grado; + Subnorma). R3 corte de censura (1-dic; 15-nov; sin corte). R4 rollos
divididos (ponderado; primera pieza; excluir divididos). R5 preset = 0 (incluir; excluir). R6 incluir los 733
rollos vistos en el Skinpass sin `SKP_PSQ` en la ruta. R7 agregar acuñamiento como covariable.
R8 excluir registros con preset mayor que el máximo bending real observado (689 kN; 2,141 registros), por si el
preset está saturado o en otra escala (S1). R9 sustituir programa del Skinpass por rodillo de trabajo (S4).

---

## 10. Confusión no medida

Planeza de entrada, estado de rodillos y decisiones del operador. Se reporta el valor de robustez de
Cinelli y Hazlett (2020) para la pendiente de corona, usando **producto** como confusor de referencia: "un
confusor no medido tendría que ser tan fuerte como el producto para anular la asociación".

---

## 11. Multiplicidad

Contrastes planeados: 1 pendiente principal + 1 secundaria; 1 control negativo; ~70 pendientes por producto (D);
9 alternativas de robustez × 2 resultados; 4 indicadores secundarios. Todos se reportan en
`contrastes_completos.csv`; en el cuerpo, solo los que responden la pregunta, con la cuenta total.

---

## 12. Traducción, experimento y datos faltantes (para Discusión y Conclusiones)

- Cada hallazgo en su peldaño, con las cuatro piezas (qué, qué implica, qué no implica, qué lo cerraría).
- **Experimento (EVOP; Box, 1957).** En una familia de productos, alternar por programa del Skinpass el preset
  estándar y un preset ajustado por la corona del MC4, dentro del rango ya usado. Unidad: programa (~62 rollos).
  Bloqueo: producto × dimensión. Resultado primario: |Y|; secundarios: defectos de inspector, elongación,
  retenidos. Volumen: se calculará con la variación de Y entre programas (sección 8.B). Reglas de paro.
- **Datos del Skinpass que faltan:** planeza de salida continua a lo ancho, campaña de rodillos por rollo,
  quién fija el preset y con qué lógica, segmento estable del rollo separado del enhebrado.

---

## 13. Exploración previa (25-nov-2026): lo que ya vimos

Para transparencia; **no** se citan como resultados.

- 94–97 % de los rollos con `SKP_PSQ` en la ruta aparece en el Skinpass 2025, en todas las formas finales.
- Fracción de la variación de Y: producto 9.7 %, dimensión 6.5 %, programa del Skinpass 61.4 % (azar 39.3 %).
  Agrupando por día en vez de programa: 56.8 % (azar 36.3 %).
- Corona relativa → Y dentro de producto × espesor × ancho × mes: −4.3 kN por punto (t agrupado = −4.1),
  correlación dentro de celda −0.02. El preset no responde a la corona (t = 0.3).
- Control negativo (inclusiones → Y): t = 0.0.
- El acuñamiento no se asocia de forma consistente con bending ni con defectos del Skinpass.

---

## 14. Supuestos, evidencia y sensibilidad

No hay más consultas posibles al Socio Formador. Cada supuesto se escribe en Metodología con su evidencia; las
limitaciones que dejan se escriben como hallazgos en la Discusión.

| # | Supuesto | Evidencia en los datos | Si es falso… | Sensibilidad |
|---|---|---|---|---|
| S1 | `Preset Bending` está en kN, como `Bending Prom. Real [kN]` | Misma escala: p1–p99 de −300 a 700 (preset) y de −355 a 449 (real); el real sigue al preset (pendiente 0.40, r = 0.51) | Y mezclaría unidades | R8; además se reporta el **bending real** (no depende de S1) como indicador secundario |
| S2 | Preset = 0 significa "sin preset", no "bending apagado" | Con preset 0 el bending real sigue activo (mediana −50 kN; real = 0 en solo 0.1 %) | Y en esos rollos sería otra cosa | R5 (incluir / excluir) |
| S3 | El preset se fija antes de procesar el rollo y no reacciona a ese rollo | Es único dentro de programa × producto × dimensión en 79 % de los grupos; no se asocia con la corona del rollo (t = 0.3) | El preset sería una respuesta, no una receta | Se describe; afecta la lectura, no el cálculo |
| S4 | El programa del Skinpass agrupa rollos con el mismo rodillo de trabajo | 73.5 % de los programas usa un solo rodillo; cada rodillo aparece en ~28 programas | El peso del programa no reflejaría estado de rodillos | R9 (rodillo en vez de programa) |
| S5 | El bending real responde a un lazo automático de planeza | El real se aparta del preset (mediana −45 kN); las señales de 2026 registran modo "AUTOMATICO BENDING" | El bending real sería una decisión manual | Se describe como supuesto del diagrama |
| S7 (v2) | Diámetro y corona de los rodillos del Skinpass (`Rodillo de Trabajo Diám./Corona Entrada`, pareja y apoyos) y las consignas `Preset Fuerza`, `Back/Front Preset Tensión` se conocen antes de procesar el rollo | El rodillo ya está montado; las consignas se fijan como el preset de bending | Serían información del mismo proceso | Se comparan modelos con y sin ellas (8.F) |
| S8 (v2) | `Temp. Acabador Sup. A/B` **no** se tratan como temperatura a lo ancho | Correlación 0.94, diferencia mediana −1 °C, ~128 °C por debajo de `Temp Acabado Real`; no hay documentación | — | No se usan |
| S6 | `Corona Salida` está en µm | Mediana 60 µm (p5–p95: 42–220) con espesor mediano de 3.5 mm: corona relativa de 1.7 %, orden físicamente plausible | Cambia la escala de la pendiente (kN por punto), no su signo ni la descomposición | Se reporta la pendiente también por desviación estándar |
| S9 (v2.3) | El registro `TENSIÓN DE ENROLLADO` del Skinpass anota el resultado de una comprobación del enrollado, no un defecto del rollo | Ningún registro antes del 19-sep-2025; casi todos con calidad ACEPTADO; las notas describen si "se corre" o "no se corre" la marca de enrollado; se aplicó sobre todo a lámina delgada | El defecto de inspector de oct–dic sería un aumento real de defectos | El defecto físico (sin esos registros) se reporta aparte; los contrastes se repiten por mitad del año |

## 15. Entregables en el repositorio

- `src/skinpass.py`: lectura de los 12 archivos, agregación por rollo, unión con MC4.
- `notebooks/07_union_mc4_skinpass.ipynb`: unión, población y comprobación de exclusiones.
- `notebooks/08_soporte_y_resultado_principal.ipynb`: secciones 7, 8.B, 8.C, 8.D.
- `notebooks/09_validacion_y_robustez.ipynb`: secciones 9 y 10.
- `notebooks/10_modelo_predictivo.ipynb`: sección 8.E.
- `outputs/tablas/contrastes_completos.csv`.
- Un solo comando en el README regenera todas las figuras y tablas del artículo.

---

## Bitácora de cambios

| Fecha | Cambio | Motivo |
|---|---|---|
| 25-nov-2026 | Versión 1 | — |
| 25-nov-2026 | Versión 1.1: preguntas a Ternium → supuestos S1–S6 con evidencia; un solo modelo de ML contra línea base; R8 y R9 | Sin más consultas posibles al Socio Formador; la guía pide un análisis principal, no un catálogo de modelos |
| 25-nov-2026 | **v1.2 · 8.B, intervalo del exceso:** se usa submuestreo por mitades de programas del Skinpass (200 réplicas sin reemplazo; IC = exceso ± 1.96 × DE entre mitades) en lugar del bootstrap con reemplazo. El bootstrap se sigue calculando y se guarda en `descomposicion_bootstrap_descartado.csv` | Al duplicar programas, el bootstrap con reemplazo sesga las fracciones de suma de cuadrados: la media de las réplicas se aleja de la estimación (dimensión 3.9 → 6.7 puntos) y el IC por percentiles no la contiene. Las mitades no duplican programas; sus réplicas quedan centradas cerca de la estimación |
| 25-nov-2026 | v1.2 · 8.C: celdas con un solo rollo se eliminan de la regresión (no aportan variación dentro de celda) y la corrección CR1 cuenta los efectos fijos absorbidos; el "efecto por una DE" usa la DE de la corona **dentro de celda** | Aclaración de implementación; conservadora (los efectos fijos no están anidados en los programas) |
| 25-nov-2026 | v1.2 · 4 (indicador 2): "defecto registrado por inspector en el Skinpass" = `Registro Automatico = 0` **y** `Linea Origen = SKP_PSQ` (5.6 % en la población analítica; la exploración daba 6.6 % sin filtrar el origen) | Los bloques de defecto del archivo del Skinpass también traen defectos con origen en el MC4 |
| 25-nov-2026 | v1.2 · 8.D: con el criterio de ≥ 300 rollos quedan 35 productos (no ~70 como estimó la exploración). Rollos divididos: 8,526 rollos MC4 ligados (no 8,787) | Solo cambia el conteo; el criterio no cambió |
| 25-nov-2026 | v1.2 · 8.E, aclaraciones antes de correr el notebook 10: "mejora clara" = el modelo baja el MAE en las 5 particiones agrupadas **y** en la temporal; el mes entra como número (1–12) porque en la partición temporal los meses de prueba no existen en entrenamiento; categorías con < 30 rollos en entrenamiento se agrupan en "OTRO" (límite de 255 categorías del modelo); la partición temporal asigna cada programa por el mes de su primera pieza para no dividirlo | El plan no definía "claramente" ni el tratamiento de categorías raras |
| 25-nov-2026 | v1.2 · 10: además del valor de robustez RV se reporta qué fracción k de la fuerza del producto bastaría para anular la pendiente | Con k = 1 la cota formal de Cinelli y Hazlett se satura (R² parcial con Y = 1) y no informa |
| 25-nov-2026 | v1.2 · 9 (V2): el signo esperado (más corona → bending más negativo) se presenta como **argumento mecánico del equipo**. Lenard (2014, cap. 12), leído completo, documenta que la planeza no uniforme de entrada dificulta la laminación de temple, pero no discute la dirección del bending; Ginzburg y Ballas (2000) no está en la lista de referencias que el equipo puede verificar | El plan pedía "confirmar con Lenard (2014) cap. 12"; la confirmación no se obtuvo y se dice así. Política del equipo: solo referencias de la Entrega I, de la guía de la Entrega final y de `referencias/` |
| 25-nov-2026 | v1.2 · 14 (S3): el preset es único en 79 % de **todos** los grupos programa × producto × dimensión y en 50 % de los grupos con ≥ 2 rollos; se reportan ambas cifras | La cifra de la exploración incluía grupos de un solo rollo |
| 25-nov-2026 | v1.2 · 12 (experimento, escrito después de ver los resultados; es una propuesta, no una estimación): (a) se agrega el factor "recentrar el preset con la mediana histórica de Y de su celda producto × dimensión" y se conserva el de "ajuste por corona" en un diseño 2²; (b) la unidad de asignación pasa de programa a **rollo, alternado dentro de cada programa** (bloqueo por programa y celda); (c) el tamaño del efecto sale de la validación agrupada del notebook 10 (`experimento_efecto_recentrado.csv`) y el volumen de la DE de \|Y\| entre programas (diseño por programa) y dentro de programa (diseño rollo a rollo) | (a) La pendiente de corona es pequeña (−3.9 kN/pp) y el nuevo factor prueba la decisión de Ternium sin costo adicional (en un 2² cada efecto principal usa todas las unidades). (b) La variación entre programas domina Y (sección 8.B): asignar por programa exigiría ~1,800 programas (~94 semanas); el preset ya cambia entre rollos de un mismo programa (S3), así que alternarlo rollo a rollo es operativamente viable y bloquea el efecto programa/periodo. (c) Se usa la mediana porque minimiza el error absoluto y Y tiene una cola negativa larga |
| 27-nov-2026 | **v2.0 · nueva sección 8.F "Predicción v2", escrita ANTES de correr el modelo.** (1) **Entradas permitidas** (conocidas antes del Skinpass): norma, grado, tipo de material, espesor y ancho objetivo, dimensión; corona relativa; temperatura de enrollado (real, real − obj, obj, bandera fuera de mín/máx); temperatura de acabado (las mismas cuatro); rodillos del Skinpass de la primera pieza (diámetro y corona del de trabajo y su pareja, diámetro de apoyos; S7); consignas de fuerza y tensión atrás/adelante (promedio ponderado por pieza; S7). **Prohibidas:** bending real, preset de bending, fuerza/tensión/elongación reales, defectos, dictámenes, identificador de programa y de rodillo, y el mes (no extrapola en la partición temporal; su importancia en 8.E fue ≈ 0). `Temp. Acabador Sup. A/B` no se usan (S8). (2) **Referencias:** media global, media por producto (norma \| grado) y media por producto × dimensión (con respaldo a producto y a global). (3) **Modelo principal:** el mismo `HistGradientBoostingRegressor` de 8.E, con la misma búsqueda pequeña de hiperparámetros. **Comparación por bloques** (para medir lo que agrega cada fuente además de norma y grado), con hiperparámetros fijos (tasa 0.05, 31 hojas): base = norma, grado, tipo, espesor y ancho objetivo, dimensión; + corona; + T. enrollado; + T. acabado; + ambas temperaturas; + corona y temperaturas (conjunto MC4); + rodillos del Skinpass; + consignas; completo. (4) **Validación:** `GroupKFold` (k = 5) por programa del Skinpass y partición temporal (programas de ene–ago → sep–nov). Error en kN (MAE, RMSE), R² y MAE por producto (productos con ≥ 300 rollos). (5) **Filtro de la etapa 2, fijado antes de ver resultados.** Se calcula (a) R² de Y explicado solo por el preset; (b) qué tan bien las entradas permitidas reconstruyen el preset (gradient boosting y tabla de búsqueda producto × dimensión × consignas redondeadas, validación agrupada); (c) un "modelo regla" Y ≈ a + b · preset reconstruido; (d) una "fórmula física" lineal con las variables de Schneeweis et al. (2020, p. 133): ancho, carga por ancho (consigna de fuerza / ancho), diámetro y corona del rodillo y corona de la lámina. **"Es una regla"** si el modelo regla (c) o la fórmula (d) logran ≥ 80 % de la ganancia en R² del modelo sobre la referencia producto × dimensión en la validación agrupada. Si el conjunto completo es una regla, el modelo principal se corre **sin consignas**; si aún lo es, se detiene. **"No predice lo suficiente"** si, contra la referencia producto × dimensión, el MAE no baja en promedio al menos **3 kN** en la validación agrupada, **o** no baja en las 5 particiones, **o** no baja en la partición temporal. **Éxito = no es regla y predice lo suficiente.** (6) **Traducción para Ternium:** MAE de \|Y\| si el preset se hubiera corregido con la predicción, contra el preset vigente, recentrar con la media global y recentrar por producto × dimensión (misma validación agrupada). | El profesor pidió descartar que el modelo aprenda una regla y respaldar las decisiones; el intento de 8.E fue débil y hacía falta algo nuevo que probar (temperatura de acabado, rodillos del Skinpass, consignas). El umbral de 3 kN es mayor que lo que agrega diferenciar por producto (0.8 kN) y que la diferencia que logró 8.E (2.1 kN); es una decisión del equipo sin respaldo bibliográfico |
| 27-nov-2026 | **v2.0 · resultados y revisión independiente (escrito DESPUÉS de correr; el criterio no cambia).** Con el criterio fijado, el modelo "tiene éxito": baja el MAE 4.2 kN contra producto × dimensión, en las 5 particiones, y 2.1 kN en la temporal; no es regla. **Pero:** (1) la referencia preregistrada resultó débil (1,416 celdas, mediana 9 rollos); la media por **producto** le gana a la referencia en las 6 particiones, y contra ella el modelo mejora 1.5 kN en la agrupada y **empeora 2.0 kN en la temporal**; (2) la ganancia viene casi toda de `Front Preset Tensión`, que coincide con la tensión medida a ±1 kN en 78 % de los registros: el supuesto S7 (que se conoce antes del rollo) **no está verificado**; (3) recentrar el preset con la **mediana por producto** deja \|Y\| en 123.8 kN, mejor que corregirlo con el modelo (130.9 kN); (4) el filtro de regla ajusta la regla lineal con predicciones dentro de muestra; repetido fuera de pliegue (revisión independiente), la conclusión "no es regla" se mantiene; (5) la "fórmula física" es una adaptación del equipo a partir de la lista de variables de Schneeweis et al. (2020, p. 133), no una fórmula de los autores. **Conclusión que se reporta:** la hipótesis no se sostiene de forma útil; el éxito formal depende de una referencia débil y de una variable de origen dudoso. Ver `docs/revision_independiente.md` y `docs/resumen_final.md` | Transparencia: los criterios no se cambian, pero se reporta lo que los hace frágiles |
| 27-nov-2026 | **Exploración de alternativas (NO son resultados; se declara igual que la sección 13).** Tras el resultado débil de 8.F se revisó, sin fijar criterios antes, qué otras preguntas son viables. Lo que ya se vio: (a) *regla de los últimos rollos*: corregir el preset de bending con la mediana de Y del producto + 0.67 × la media del residuo de los 3 rollos previos del mismo programa deja \|Y\| en 100.3 kN en programas no vistos (hoy 134.6; mediana por producto 123.8) y en 104.6 kN en sep–nov (hoy 137.9); sin tabla de producto, 102.6 kN. Entre rollos consecutivos del mismo producto y dimensión con cambio de preset (3,279 pares), el bending real se movió 0.06 por cada 1 de preset. (b) *Consigna de fuerza*: \|fuerza real − `Preset Fuerza`\| es 1,224 kN; usar la mediana real por producto × dimensión lo deja en 294 kN (313 kN en sep–nov); la fuerza real es ~19 % menor que la consigna (mayor en espesores ≤ 2 mm). (c) *Receta de bending*: mediana global de Y −45 kN; un producto con mediana −515 kN en 100 % de sus 336 rollos; 3.9 % de rollos con preset mayor que el máximo real observado. (d) *Condición de llegada de la Entrega I → Skinpass*, dentro de producto × dimensión: +1.6 pp de defecto de inspector, sin diferencia en tiempo de proceso; defectos de forma: solo 86 rollos. (e) *Señales de 2026* (un archivo de tres, 1,509 rollos): intervención manual de bending en 83 % de los rollos, concentrada al inicio; el significado de las señales y la definición de "preset" en ellas no están verificados. **Si el equipo elige alguna, los criterios se fijan en esta bitácora antes del análisis formal**, y se declara que estos números ya se habían visto (k = 0.67 y "3 rollos" se eligieron en esta exploración) | El equipo pidió alternativas que aporten valor a Ternium; se registra para que la exploración no se confunda con un resultado planeado |
| 27-nov-2026 | **Exploración (continuación; NO son resultados).** Criterios de "mala condición" de la Entrega I → defectos en el Skinpass, ahora con efectos fijos de producto × dimensión × mes y errores agrupados por programa (20 comparaciones): mala condición → defecto de inspector −0.12 pp [−0.64, +0.40]; cuña +0.14 [−0.47, +0.76]; corona alta −0.67 [−1.59, +0.25]; temperatura fuera de tolerancia +0.49 [−1.07, +2.04]. **Corrige el inciso (d) de la entrada anterior:** el "+1.6 pp" (y +3.2 pp para corona) salía sin el mes y sin error estándar; con el mes desaparece. Única asociación con IC que excluye cero y signo positivo: temperatura fuera de tolerancia → RETENIDO en el Skinpass +4.2 pp [1.3, 7.0], sin corregir por las 20 comparaciones y posiblemente arrastre de reglas del dictamen (por verificar). Descomposición del defecto de inspector: producto 10.7 puntos por encima del azar, programa del Skinpass 26.5 (30 permutaciones, sin IC). 83 % de los rollos con defecto de inspector tienen un defecto de enrollado (tensión de enrollado o mal enrollado) | El equipo propuso explicar los defectos del Skinpass con producto, corona y temperatura; se revisó antes de recomendarlo |
| 27-nov-2026 | **v2.1 · nueva sección 8.G "Pregunta integrada", escrita ANTES de la corrida formal** (parte de sus números ya se vio en las dos exploraciones anteriores; se declara). **Pregunta:** ¿lo que se sabe del rollo al salir del MC4 (producto, dimensión, corona, cuña y temperatura) explica lo que pasa en el Skinpass, tanto la corrección de bending como los defectos? **Población:** la analítica del artículo (paso 4). **Exposiciones (familia principal):** los tres criterios de "mala condición" de la Entrega I tal como se declararon entonces (C1 \|cuña\| > 1 % del espesor; C2 corona relativa sobre el p90 de su rango de espesor, con los umbrales de la Entrega I en `outputs/tablas/umbrales_corona.csv`; C3 temperatura de enrollado fuera de [mín, máx]) y la bandera "mala condición". **Familia secundaria (continuas):** corona relativa, \|cuña relativa\|, desviación de temperatura de enrollado y de acabado. **Resultados:** Y (kN), \|Y\| (kN), defecto de inspector con origen en el Skinpass (pp), defecto de enrollado (TENSIÓN DE ENROLLADO o MAL ENROLLADO, de inspector, origen Skinpass; pp) y RETENIDO en el Skinpass (pp; indicador, no resultado, por el Fenómeno 1). Defectos de forma (86 rollos) y de superficie: solo descriptivos. **Modelo:** el de 8.C (`fe_ols`): efectos fijos de producto × dimensión × mes, errores agrupados por programa del Skinpass; cada criterio por separado (20 contrastes principales) y las continuas juntas (20 secundarios); probabilidad lineal para los resultados binarios (decisión del equipo). **Multiplicidad:** Benjamini–Hochberg dentro de cada familia. **Regla de lectura, fijada antes:** un criterio "se nota" si q ≤ 0.05 en la familia principal **y** conserva signo con IC que excluye cero en al menos 4 de las 6 alternativas de robustez; si no, "no se distingue de cero" y se reporta el intervalo como lo que se puede descartar. **Robustez:** (a) celda sin mes; (b) errores agrupados por día; (c) sin rollos divididos; (d) cortes movidos, como prometió la Entrega I: C1 a 0.5 % y 2 %, C2 a p80 y p95; (e) ene–ago; (f) sep–nov. **Control negativo:** inclusiones del MC4 → cada resultado. **Descomposición** (8.B, 100 permutaciones, IC por mitades de programas): tipo → producto → dimensión → programa para defecto de inspector, defecto de enrollado y \|Y\|; y sustituyendo programa por día (V4). **Comprobación de arrastre de reglas** para RETENIDO: repetir ajustando por el dictamen del MC4 y contar cuántos retenidos traen un defecto con origen MC4. **Curva por deciles** de corona → defecto de inspector (¿solo importa la corona anormal?; Yoshida, 1984, p. 212). **Descriptivo adicional (exploratorio, sin contraste):** tasa de defecto por tipo, rango de espesor, rollo dividido, turno, rodillo de trabajo; concentración por programa; persistencia dentro del programa; relación entre \|Y\| y defectos. No se ajusta ningún modelo de aprendizaje automático | El equipo eligió integrar los datos del Skinpass sin alejarse de la pregunta de la Entrega I; se busca explicar, no predecir. Los cortes de la Entrega I se declararon antes de tener datos del Skinpass, por eso se usan sin cambio |
| 27-nov-2026 | v2.1 · 8.G, descriptivo exploratorio ampliado **después de ver la primera corrida** (se declara): se agregan la tasa de defecto de inspector por mes del Skinpass y por usuario anonimizado del registro del Skinpass, y la persistencia dentro de la misma celda producto × dimensión × mes | La tasa varía de 0.6 % a 26.8 % entre rodillos de trabajo y sube a 44 % cuando el rollo previo del programa tuvo defecto; hay que saber si eso es del rodillo, del periodo, de quién registra o del producto que se procesa seguido |
| 27-nov-2026 | v2.1 · 8.G, **resultado agregado después de ver los datos (post hoc; se declara antes de correrlo):** "defecto físico de inspector" = defecto registrado por inspector con origen en el Skinpass, **excluyendo** TENSIÓN DE ENROLLADO, FALTA DE MUESTRA y FALLA DE EQUIPO. Se repiten con él los contrastes de la familia principal y secundaria, la descomposición y la tasa por mes. No entra en la regla de lectura fijada antes; se reporta aparte | El descriptivo mostró que TENSIÓN DE ENROLLADO pasó de 63 registros en ene–sep a 2,846 en oct–dic, que 99.9 % de esos rollos queda ACEPTADO y que sus observaciones son del tipo "PRUEBA: NO SE CORRE MARCA DE ENROLLADO". Parece el registro de una comprobación, no un defecto; con él dentro, "defecto de inspector" mide sobre todo el periodo (Fenómeno 1 extendido al Skinpass) |
| 27-nov-2026 | v2.1 · 8.G, comprobación agregada por la literatura (post hoc; se declara antes de correrla): repetir los contrastes de los criterios para defecto de inspector y defecto físico **solo en las celdas con al menos un defecto**, y contar cuántas celdas no tienen ninguno | Beck (2018, preimpreso) advierte que, con efectos fijos, el modelo lineal también cuenta las celdas sin ningún caso, lo que puede acercar el efecto a cero |
| 27-nov-2026 | v2.1 · 8.G, tras la revisión independiente (`docs/revision_pregunta_integrada.md`): (1) **análisis exploratorio agregado, declarado antes de correrlo:** dentro de los rollos con registro de TENSIÓN DE ENROLLADO, resultado "la marca se corre" (alguna observación con "SE CORRE" que no sea "NO SE CORRE") contra los criterios de la Entrega I, crudo y dentro de celda; (2) se corrige el rótulo de la alternativa (f): es sep–dic, no sep–nov (incluye programas que terminan en diciembre); (3) se corrigen en `docs/pregunta_integrada.md` las cifras y las frases que la revisión marcó como exageradas | La revisión encontró que 17 % de esos registros dice que la marca sí se corre: es la medición más directa de un problema de enrollado y conviene mirarla, aunque sea exploratoria y con pocos rollos |
| 28-nov-2026 | **Exploración (NO es resultado):** descomposición de la corona relativa de salida del MC4 en tipo → familia (norma) → producto → dimensión → programa del MC4, en la población analítica, con 30 permutaciones y sin intervalo | El profesor puso como ejemplo de contribución descriptiva que los productos de una familia lleguen con coronas relativas casi indistinguibles; se revisa si es el caso antes de decidir el enfoque de la pregunta |
| 28-nov-2026 | **v2.2 · El equipo adopta la pregunta del artículo:** "En los rollos que el MC4 envió al Skinpass en 2025, ¿cuánto de la condición con que llega el rollo y de lo que el Skinpass tiene que corregir depende del producto, y cuánto de la dimensión y de la tanda? ¿Y cuáles de los registros de calidad del MC4 y del Skinpass reflejan un problema real del rollo?" Clases (guía del profesor): descriptiva para la decisión (principal) y auditoría de etiquetas (secundaria); lo predictivo queda como complemento y no hay parte causal. "Tanda" = columna `Programa` del MC4 para la condición de llegada y `Programa` del Skinpass para la corrección y los defectos. **Análisis nuevos, fijados ANTES de correrlos (sección 8.H):** **(1) Descomposición de la condición de llegada** (formaliza la exploración del 28-nov): corona relativa, \|cuña relativa\|, desviación de temperatura de enrollado y bandera de mala condición, en tipo → producto → dimensión → programa del MC4, 100 permutaciones, IC por mitades de programas del MC4 (200 réplicas); se repite con la dimensión antes que el producto (sin IC) porque la corona relativa depende mecánicamente del espesor. **(2) Auditoría de etiquetas con árboles poco profundos** (guía del profesor; Kaufman et al., 2012): árbol de decisión de profundidad ≤ 2 (`DecisionTreeClassifier`, hojas ≥ 50 rollos, clases balanceadas, semilla fija), evaluado fuera de muestra con 5 particiones agrupadas por programa. Casos: (a) dictamen RETENIDO del MC4 ← número de defectos registrados; (b) seis defectos del MC4 que parecen reglas de tolerancia (espesor, ancho, temperatura de enrollado, temperatura de acabado, peso de más, peso de menos) ← margen de la medición por rollo contra su mínimo y su máximo; (c) RETENIDO en el Skinpass ← retenido en el MC4, trae defecto con origen MC4 y número de defectos en el registro del Skinpass; (d) registro de TENSIÓN DE ENROLLADO ← día del año y espesor objetivo. Métricas: precisión y exhaustividad de la clase positiva, F1 y exactitud junto a la exactitud de decir siempre la clase mayoritaria (con etiquetas raras la exactitud sola engaña). **Criterio fijado:** "la etiqueta es una regla sobre esas columnas" si precisión ≥ 0.95 **y** exhaustividad ≥ 0.95 fuera de muestra. **(3) Regresión logística como comprobación** de los contrastes de defectos (guía del profesor): defecto de inspector y defecto físico ~ criterios de la Entrega I + producto (los de ≥ 300 rollos; el resto "OTRO") + dimensión + mes + tipo; se reporta la diferencia promedio de probabilidad en puntos porcentuales con IC por remuestreo de programas del Skinpass (200 réplicas). **Criterio fijado:** "coincide" con el modelo lineal de efectos fijos si llega a la misma lectura (el IC incluye o no el cero, mismo signo cuando no lo incluye). No se agregan redes neuronales ni un clasificador predictivo de defectos: no contestarían una pregunta del artículo | El equipo eligió la pregunta; el profesor pidió que cada herramienta del módulo conteste una pregunta concreta. Los árboles contestan "¿esta etiqueta es una regla?"; la logística, "¿el resultado depende de haber usado un modelo lineal?" |
| 28-nov-2026 | v2.2 · 8.H, casos de auditoría agregados **después de ver la primera corrida** (post hoc; se declaran antes de correrlos): (a2) dictamen RETENIDO del MC4 ← número de defectos del rollo cuyo propio dictamen es RETENIDO; (c2) RETENIDO en el Skinpass ← número de defectos del registro del Skinpass cuya propia calidad es RETENIDO. Además, descriptivo de la desviación de temperatura de enrollado por producto | El caso (a) registrado ("número de defectos") **no** reconstruye el dictamen (precisión 0.72, exhaustividad 0.65): 88.5 % de los rollos tiene algún defecto. La concordancia de 99.9 % de la Entrega I era con "algún defecto con dictamen RETENIDO", no con "algún defecto"; hay que auditar esa columna. La desviación de temperatura salió con 77 puntos del producto, muy distinto de corona y cuña: se revisa si es un desfase sistemático por producto |
| 28-nov-2026 | v2.3 · Artículo final con la pregunta adoptada (v2.2). **No se corre ninguna estimación nueva**: el artículo se arma con las tablas ya guardadas (`integrada_*`, `h_*`, `prediccion_v2_*` y las de los notebooks 07–10). Decisiones de presentación, tomadas por el equipo antes de armar figuras: **(1)** la corona relativa, continua y sin cortes, es la condición de llegada principal; la cuña y la desviación de temperatura se reportan aparte como secundarias; el indicador compuesto "mala condición" de la Entrega I queda en el anexo y en el repositorio. **(2)** Resultados lleva seis figuras y tablas: soporte; descomposición (producto, dimensión, tanda) de la corona de llegada y de la corrección de bending; contrastes condición de llegada → resultados del Skinpass con el control negativo; auditoría de etiquetas (precisión y exhaustividad de un árbol de profundidad ≤ 2); registros de tensión de enrollado y defectos físicos por mes; tabla del modelo predictivo (notebook 11) contra la referencia por producto. Salen del cuerpo las 35 pendientes por producto y la figura de robustez (quedan en el repositorio y en la tabla completa de contrastes). **(3)** El experimento propuesto es el ya escrito (preset vigente contra preset recentrado con la mediana histórica de su celda producto × dimensión, rollo a rollo dentro de la tanda); la regla de "los últimos rollos de la tanda" no entra con cifras porque es exploración. **(4)** Para las etiquetas se propone una revisión a ciegas por inspectores. **(5)** Únicos cálculos nuevos, descriptivos: conteos de soporte (tandas del MC4 y rollos por tanda), la serie mensual de rollos con registro de tensión de enrollado, y el recuento reproducible de cifras que ya se habían reportado en `docs/` a partir de la exploración (registros de tensión de enrollado por fecha y calidad; registros del defecto de espesor por tipo y ubicación; rollos con espesor fuera de tolerancia), los rollos con cada criterio de llegada y las celdas que tienen rollos con y sin él, y la fracción de la varianza del preset de bending que corresponde al tipo, al producto y a la dimensión. La tabla completa de contrastes (`contrastes_completos.csv`) incorpora los contrastes de los notebooks 12 y 13 | Retroalimentación de la Entrega I (el compuesto está dominado por la cuña, que Ternium indicó que no es prioritaria; figuras con n y letra legible) y guía de la Entrega Final (máximo seis figuras y tablas en Resultados; un análisis principal con dos o tres comprobaciones) |
| 28-nov-2026 | v2.4 · Versión compacta del artículo, a petición del equipo (unas 8 páginas de cuerpo). **Ningún análisis ni cifra cambia.** Pasan del cuerpo a los anexos: la tabla de población, la tabla de variables, el detalle de las comprobaciones V1–V4 y la tabla del modelo predictivo (Resultados queda con cinco figuras y tablas). Tras la revisión independiente del artículo se agregaron conteos descriptivos de soporte por criterio y se redibujó el diagrama con el periodo actuando sobre las dos líneas y sobre lo que se registra. La versión larga se conserva en `articulo/secciones_version_larga/` | El equipo pidió un artículo más corto y fácil de leer; la guía pide un análisis principal con dos o tres comprobaciones, no un catálogo |
| 28-nov-2026 | v2.5 · Dos cálculos nuevos, **post hoc**, pedidos por una revisión del artículo compacto y declarados antes de correrlos. **(1) Sensibilidad del volumen del experimento.** El tamaño del efecto usado hasta ahora (recentrar el preset con la mediana histórica de Y por producto × dimensión) supone que el bending real no cambia al mover el preset. Se repite el mismo cálculo, con las mismas cinco particiones agrupadas por programa, suponiendo que el real sigue al preset con la pendiente observada entre rollos (S1: pendiente del bending real sobre el preset): si el preset se mueve m, Y pasa a Y − (1 − pendiente)·m. Con ese efecto se recalcula el número de rollos y de semanas con la misma fórmula de potencia (80 %, α = 0.05). La pendiente es una asociación entre rollos, no un efecto: el cálculo es un segundo escenario, no una estimación. **(2) Contrastes dentro de la misma tanda del MC4.** El diagrama deja abierto el camino tanda del MC4 → planeza de entrada → corrección, que el ajuste por producto, dimensión y mes no cierra. Como la tanda del MC4 está en los datos, se repiten los 20 contrastes principales y los 20 secundarios con efectos fijos de celda × tanda del MC4 (misma especificación, errores agrupados por programa del Skinpass, Benjamini–Hochberg dentro de cada familia). **Lectura fijada antes:** es una comprobación de robustez; se reporta cuántos rollos quedan con comparación, y si algún contraste cambia de lectura respecto al principal (intervalo que excluye o no el cero). No cambia la regla de la sección 8.G. **Además, cambios al experimento propuesto (sin cálculo):** el resultado primario pasa a ser el tiempo o la longitud que tarda el bending en estabilizarse al inicio del rollo, medido con la señal a lo largo del rollo, porque \|Y\| baja por construcción cuando el preset se acerca al valor final; \|Y\| queda como comprobación de que la intervención se aplicó, y el volumen para la medida primaria se fija con un piloto | Revisión del equipo al artículo compacto: (1) \|Y\| baja por aritmética al mover el preset; (2) el volumen supone que el real no sigue al preset, y S1 dice que sí lo sigue; (3) camino abierto por la tanda del MC4 |
| 29-nov-2026 | v2.6 · Cambios pedidos por una revisión del artículo, declarados antes de correrlos. Todos son **post hoc**. **(1) Reproducibilidad:** `integrada_periodo.json` se generó en una exploración y ningún notebook lo escribía; ahora lo escribe el notebook 12 con la función `pregunta_integrada.periodo` (mismas definiciones; debe reproducir las cifras ya publicadas). **(2) Valor de robustez de Cinelli y Hazlett con el t de MCO.** Hasta ahora se calculó con el t de errores agrupados; el método define el R² parcial con el t clásico. Se recalculan el valor de robustez (q = 1), el valor al nivel α = 0.05 y el múltiplo del producto que anula la asociación, con el error estándar de MCO de la misma regresión. **(3) Errores agrupados por las dos tandas a la vez.** Los 20 contrastes principales y los 20 secundarios se repiten con errores agrupados en dos vías (tanda del MC4 y tanda del Skinpass; estimador V_MC4 + V_SKP − V_intersección, Cameron y Miller, 2015), misma especificación y mismos efectos fijos. Lectura fijada antes: comprobación; se reporta cuántos contrastes cambian de lectura (intervalo que excluye o no el cero) respecto al agrupamiento principal. **(4) Por qué la baja de \|Y\| es mayor si el real sigue al preset.** Se calcula, con las mismas particiones, la baja de \|Y\| fuera de muestra al sumar al preset una fracción f de la mediana histórica, para f de 0 a 1; si el máximo queda por debajo de 1, restar la mediana completa se pasa (medianas por producto × dimensión sobreajustadas). **(5) Calibración de la regla de paro por simulación** (10,000 réplicas, semilla fija): con la tasa histórica de defecto físico y los rollos por semana y por brazo, probabilidad de que la regla "la tasa del brazo recentrado supera a la del otro en más de un punto porcentual dos semanas seguidas" se active sin diferencia real, y de que se active si la tasa del brazo recentrado se duplica o se triplica. Sin datos nuevos: solo usa la tasa y el volumen ya reportados. **(6) Experimento, sin cálculo:** se fija la regla operativa del resultado primario (cuándo se considera estable el bending), la reducción mínima que vale la pena y la fórmula del volumen a partir de un piloto de dos semanas; las señales de 2026 no se usan. Regla escrita en el artículo (convenciones del equipo, sin respaldo en datos de 2025, por confirmar con Ternium): el valor de régimen es la mediana del bending en la segunda mitad del rollo; el bending está estable desde el primer punto a partir del cual permanece a menos de 10 kN de ese valor durante 20 m seguidos; si el ruido en régimen supera la banda, se amplía a dos desviaciones estándar de ese ruido sin comparar los brazos; reducción mínima que vale la pena, 10 m por rollo (la que reporta Charlier et al., 2002, p. 37); volumen por brazo n = 2(z₀.₉₇₅ + z₀.₈₀)² s²/δ² con δ = 10 m y s estimada con las dos primeras semanas, juntando los brazos. **(7) Redacción:** las inclusiones dejan de presentarse como control negativo de la retención (el diagrama contiene el camino inclusiones → etiquetas del MC4 → etiquetas del Skinpass: es arrastre); a Charlier se le atribuye que el perfil de entrada no se medía en su molino (p. 44), no la planeza | Revisión del equipo al artículo y al repositorio (29-nov): archivo sin código que lo genere, valor de robustez con el t equivocado, limitación de agrupamiento que podía atenderse, resultado primario y regla de paro sin definir |
