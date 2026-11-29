# Revisión de literatura: bending del Skinpass (real − preset)

Fecha: 27-nov-2026. Se hizo a petición del equipo, que reemplazó la regla de "no agregar fuentes nuevas".

**Cómo se hizo.** En las búsquedas web solo se usaron términos técnicos generales (por ejemplo "skin pass mill
work roll bending flatness"). Nunca se escribieron nombres de empresa, planta o proyecto, ni datos o números
nuestros. Solo se descargaron PDF con permiso legal claro (acceso abierto o informe público de la UE). Todos se
revisaron antes de copiarse a `referencias/`. De los artículos de pago solo se da el DOI. Cada cita textual se copió
del texto del PDF o del resumen publicado. Las páginas son las **impresas en el documento**. Cuando no hay número
impreso, se indica la página del PDF. En Schlang et al. (1999) y Lee (2003) las páginas citadas son las del PDF
(1–6 y 1–5).

**Advertencia.** Todas las fuentes nuevas están pendientes de revisión humana. Hay que cotejarlas en
`articulo/VERIFICAR_REFERENCIAS.md` antes de citarlas en el artículo.

---

## 1. Resumen por tema

### (a) Qué es el bending del rodillo de trabajo en el Skinpass y por qué importa

El Skinpass (laminador de temple) deforma la lámina muy poco: alrededor de 0.5–5 % según Lenard (2014, p. 291) y
cerca de 1 % según Kijima y Bay (2008, p. 1313). Entre sus fines está dejar la lámina plana. Los rodillos se doblan
bajo la carga. El bending es una fuerza hidráulica que se aplica en los extremos (cuellos) del rodillo de trabajo
para corregir esa flexión. Así el hueco entre rodillos se ajusta al perfil de la lámina.

El control tiene dos partes:

- **Preset (consigna inicial).** Se fija antes de que entre el rollo, para que la punta salga plana.
- **Lazo cerrado.** Después, un medidor de planeza (rodillo de forma) corrige el bending en tiempo real.

Así lo describen Ogasahara et al. (2020, p. 2886) y el informe europeo de Charlier, Detry, Morgan et al. (2002,
pp. 34–35). Ese informe dice que el preset óptimo "es difícil de determinar". También dice que cuanto más lejos está
el preset del valor estable, más tarda el control en estabilizarse y más largo es el tramo con defecto en la punta
(p. 36).

### (b) Qué afecta la planeza, la fuerza y el bending en el Skinpass

- **Dureza o resistencia del acero (grado).** Junto con el espesor, es lo que más pesa en la fuerza de laminado
  (Charlier et al., 2002, p. 23). También cambia cuánto responde la planeza a un cambio de bending (pp. 29, 31, 36).
- **Perfil (corona) de la lámina que llega.** El preset del bending se calculó buscando "el bending que hace que el
  perfil del rodillo coincida con la corona de la lámina" (p. 27). Un simulador comercial mostró que el perfil de
  entrada es, "por mucho", lo que más pesa en la forma final (p. 32). Pero la corona **no** cambió la eficacia del
  bending (p. 29). Además, la planeza de entrada varía y no se mide, y eso arruinó la validación del modelo
  (pp. 31, 45). Schneeweis et al. (2020, pp. 132–133) también ajustan el modelo de bending con el perfil de entrada
  que viene del laminador en caliente.
- **Temperatura de enrollado y de acabado.** No se encontró ninguna fuente que las ligue **directamente** con el
  bending del Skinpass. Yoshida (1984) explica que las ondas de orilla aparecen *a la entrada del Skinpass*, después
  del enfriamiento, aunque la lámina saliera plana del laminador. La causa son esfuerzos residuales del enfriamiento.
  Según la experiencia de planta que reporta, no aparecen si se enrolla arriba de 570 °C (p. 212). Lo que importa
  es la **diferencia de temperatura a lo ancho** (orilla contra centro) en el acabado y en el enfriamiento, no el
  promedio (pp. 212, 220). En un estudio de laboratorio, Xue y Fei (2024, p. 1) encontraron que la temperatura de
  enrollado fue el factor que más influyó en el esfuerzo residual.
- **Rodillos del Skinpass.** El modelo de bending de Schneeweis et al. (2020, p. 133) usa el diámetro, la corona y
  el desgaste de los rodillos. Charlier et al. (2002, p. 44) encontraron que dos tipos de rodillo difieren casi el
  doble en rigidez y requieren prácticas distintas.

### (c) Predicción con datos (aprendizaje automático) en laminación

- **Skinpass.** Hay poco. Lenard (2014, p. 299) cita a Wiklund y Sandberg (2002), que lograron buena predicción de
  la *fuerza* con modelos neuronales e híbridos. El modelo de fuerza de Charlier et al. (2002, p. 25) quedó centrado,
  pero con un error promedio de 14 %, que los autores atribuyen a la variación de propiedades dentro de un mismo
  grado.
- **Bending en caliente.** Li et al. (2020) predicen el *nivel* de bending real con R² ≈ 0.97 (Tabla 3, p. 8). Ojo:
  usan la fuerza de laminado medida en ese momento como entrada, mezclan los datos al azar en la validación cruzada
  (p. 5), trabajan con un rango muy estrecho de anchos y espesores (p. 5) y no predicen la diferencia contra el
  preset. **No es comparable** con nuestro R² de 7 %.
- **Fuerza en caliente.** Hwang et al. (2020) usan gradient boosting (XGBoost) y redes neuronales. En lugar de
  predecir la fuerza directamente, predicen una variable del modelo físico, por estabilidad (p. 153123).

### (d) Modelos físicos: ¿se puede calcular el bending con una fórmula?

Sí, en parte. El preset se calcula con modelos de flexión de rodillos:

- vigas, elementos finitos o funciones de influencia, más un modelo de fuerza (Schneeweis et al., 2020, pp. 131–133);
- un modelo de perfil con integración numérica de la flexión (Charlier et al., 2002, pp. 26–27);
- una regresión lineal por mínimos cuadrados: `CB = CBo + Km·espesor + Kw·ancho + Kh·dureza` (p. 36).

Pero los mismos autores dicen que la respuesta de la planeza al bending "quizá es demasiado compleja para modelarse
con desarrollos físicos y matemáticos simples" (p. 32). Lenard (2014, pp. 294, 302) señala que los modelos
clásicos fallan con reducciones tan pequeñas y que casi nunca se comparan contra datos reales. **Conclusión:** hay
fórmulas para el preset, pero no explican la corrección que hace el lazo, porque esa depende de la planeza de
entrada, que no se mide.

### (e) Real − preset como resultado y aprendizaje de modelos de preset

- **Respaldo directo (una fuente).** Charlier et al. (2002, p. 37) llaman a esta diferencia el
  **"pre-set computation error"**. La definen como la diferencia entre el bending preset y el bending en régimen
  estable. Usan su promedio y su desviación estándar para evaluar el nuevo preset: la desviación bajó más de 50
  toneladas entre 1996 y 1998. En las conclusiones, la reducción de este error es "la principal mejora" (p. 45).
  **Diferencia con nuestro Y:** ellos usan el bending *estable*. Nosotros usamos el *promedio* del rollo, que incluye
  el tramo de transición. **Advertencia:** en ese mismo periodo, la planeza promedio fue *peor* (p. 37).
- **Respaldo directo, solo resumen.** Bai y Wang (2011) calculan un coeficiente de aprendizaje para el preset del
  bending "por contraste entre el bending medido y el calculado por el modelo" (resumen, en un laminador en frío).
- **Respaldo indirecto (aprendizaje del error de un modelo físico).** Schlang et al. (1999, Siemens): una red
  neuronal estima "el error inherente" del modelo matemático y se adapta en línea a la "forma del día" del
  laminador (pp. 2–3). Lee (2003, POSCO) corrige el modelo de fuerza con el cociente medido/calculado. Ese cociente
  se suaviza y se guarda por tamaño y química. Lee advierte que solo funciona bien cuando se laminan seguidas piezas
  similares (p. 2 del PDF). Ogasahara et al. (2020, pp. 2887, 2891) tratan el "setup error" como una perturbación
  que el control dinámico debe corregir.
- **Lo que falta.** No se encontró ningún estudio que intente predecir el error del preset de bending *del Skinpass*
  con datos del laminador en caliente (corona y temperaturas).

### (f) Valor para el productor

Charlier et al. (2002) mencionan tres beneficios:

- Un preset más cercano acorta el tramo de transición: unos 10 m en promedio (p. 37).
- La confianza de los operadores subió: el uso del control automático pasó de 70 % a 89 % (p. 37).
- Reprocesar un rollo con defecto "toma tiempo y daña las propiedades mecánicas" (p. 34).

Schlang et al. (1999, p. 4) dicen que los modelos híbridos aumentan la calidad y reducen la chatarra. Ogasahara et
al. (2020, p. 2894) muestran un ejemplo en que el error de planeza bajó de ~15 a ~3 unidades I con mejor control.
**No se encontró ninguna fuente abierta con costos en dinero** de los defectos de planeza o de un mejor preset en
el Skinpass. El valor monetario es una **decisión del equipo sin respaldo** y hay que pedirlo al socio formador.

---

## 2. Tabla de decisiones

"Leído": **completo** = se leyó el texto completo del PDF; **resumen** = solo el resumen o los metadatos.

| Decisión | Fuente | Página | Qué dice exactamente | Respaldo | Leído |
|---|---|---|---|---|---|
| Resultado Y = real − preset | Charlier et al. 2002 | 37 | "the evolution of the pre-set computation error is shown. For the year 1998, the mean difference between the bending pre-set and the bending in steady state phase has been calculated, as well as its standard deviation." | **Directo** (ellos usan bending estable, no el promedio del rollo) | Completo |
| Resultado Y = real − preset | Charlier et al. 2002 | 45 | "The main improvement was found in the decrease of the pre-set computation error and thus in the decrease of the length of the transient phase." | Directo | Completo |
| Resultado Y = real − preset | Bai y Wang 2011 | Resumen | "Adaptive learning coefficient of bending force presetting model is calculated by contrast between measured and model calculated actual bending force" | Directo (laminador en frío) | Resumen |
| Resultado Y = real − preset | Schlang et al. 1999 | 1 | "The models describe the technical process adequately, though, of course, never exactly. Because of this, a post-calculation is performed, which compensates for the error by continuously adapting the models" | Indirecto | Completo |
| Usar bending (por qué estudiarlo) | Charlier et al. 2002 | 35 | "In practice, the optimum work-roll-bending set-up at the beginning of each coil is difficult to determine and so a small shape defect is normally present after processing on the head end." | Directo | Completo |
| Usar bending (por qué estudiarlo) | Charlier et al. 2002 | 36 | "The further the pre-set bending value is from the steady-state value (which assures a correct flatness on average), then the longer the control system takes to settle." | Directo | Completo |
| Usar bending (por qué estudiarlo) | Ogasahara et al. 2020 | 2886 | "Control of skin pass rolling consists of setup control, which sets the rolling conditions and manipulated variables (MVs) to achieve the desired flatness and elongation at the top end of the strip" | Directo | Completo |
| Usar bending (por qué estudiarlo) | Schneeweis et al. 2020 | 131 | "Most crucial for a cost and production efficient operation of a skin pass mill with tight tolerances are flatness settings and control strategy." | Directo | Completo |
| Variables de producto (norma + grado) | Charlier et al. 2002 | 27 | "A working point was defined by a set of primary data - these were the strip tensile strength (or steel grade), the strip width and the strip thickness." | Directo (como resistencia; norma + grado es nuestro sustituto: indirecto) | Completo |
| Variables de producto (norma + grado) | Charlier et al. 2002 | 36 | "CB = CBo + Km * thickness + Kw * width + Kh * hardness" | Directo | Completo |
| Variables de producto (norma + grado) | Charlier et al. 2002 | 25 | "the scattering was relatively high, the average error of the prediction being as high as 14 %. This last observation can be related to the influence of the scatter of the mechanical properties." | Directo (advierte que el grado no basta: hay variación dentro del grado) | Completo |
| Corona relativa | Charlier et al. 2002 | 27 | "it was then possible to compute the bending effort that made the roll profile perfectly match the strip crown." | Directo para la corona. Usar corona **relativa al espesor**: decisión del equipo sin respaldo | Completo |
| Corona relativa | Charlier et al. 2002 | 32 | "The strip entry profile however, is shown to have by far the greatest impact on the strip shape." | Directo (en simulación) | Completo |
| Corona relativa (en contra) | Charlier et al. 2002 | 29 | "Figure 29 clearly highlights the absence of influence of the strip crown on the ΔΠ/ΔΒ gain" | Directo, **en contra**: la corona no cambia la eficacia del bending | Completo |
| Corona relativa (en contra) | Yoshida 1984 | 212 | "(3) The edge wave is not related to the thickness profile as far as it is not abnormal." | Indirecto, **en contra** (ondas de orilla tras enfriar) | Completo |
| Corona relativa | Schneeweis et al. 2020 | 133 | "Bending model, considering strip width, actual line-load, roll diameters, roll crown, roll wear and incoming strip profile with auto adaption of strip profile" | Directo | Completo |
| Temperatura de enrollado | Yoshida 1984 | 212 | "In thin and wide hot rolled steel strips, edge waves are often observed at the entry side of a skin pass mill after cooling even if the flatness from after the rolling stage to before the coiling stage is good." | Indirecto (planeza a la entrada del Skinpass, no bending) | Completo |
| Temperatura de enrollado | Yoshida 1984 | 212 | "(2) The edge wave is not observed when the strip is coiled at a temperature higher than 570 °C." | Indirecto (experiencia de planta, no medición propia) | Completo |
| Temperatura de enrollado | Xue y Fei 2024 | 1 | "the coiling temperature was the most influential factor on grain size and residual stress among the cooling process parameters" | Indirecto (laboratorio, acero de baja aleación) | Completo |
| Temperatura de acabado | Yoshida 1984 | 212 | "(2) The residual stress becomes small when the transverse distributions of finishing temperature and of water-cooling rate after rolling are small." | Indirecto **débil**: habla de la diferencia orilla-centro, no del promedio ni de la desviación contra el objetivo | Completo |
| Rodillos del Skinpass (diámetro, corona) | Schneeweis et al. 2020 | 133 | "Bending model, considering strip width, actual line-load, roll diameters, roll crown, roll wear and incoming strip profile" | Directo | Completo |
| Rodillos del Skinpass (diámetro, corona) | Charlier et al. 2002 | 44 | "These roll are almost twice as stiff as the traditional A.I.C. rolls leading to a requirement for different operating practices for each roll type." | Directo (tipo de rodillo) | Completo |
| Consignas de fuerza y tensión como entradas | Ogasahara et al. 2020 | 2886 | "elongation control to a fixed target value is often insufficient to achieve strip flatness when rolling force manipulation for elongation control causes work roll deflection." | Directo (la fuerza dobla el rodillo) | Completo |
| Consignas de fuerza y tensión como entradas | Schneeweis et al. 2020 | 131 | "the correlation between bending and roll force becomes non-linear. Only at higher mill stand loads the bending roll force behavior gets linear" | Directo | Completo |
| Consignas de fuerza y tensión como entradas | Charlier et al. 2002 | 27 | "the risk of saturation (bending effort > 400 tonnes) increases with the strip width, the tensile strength and the elongation." | Directo (elongación ≈ fuerza). Para la tensión: indirecto | Completo |
| Modelo gradient boosting | Hwang et al. 2020 | 153123 | "As learning models, deep neural networks (DNN) and gradient boosting-based decision tree models were used." | Indirecto (fuerza en caliente, no bending del Skinpass) | Completo |
| Modelo gradient boosting | Li et al. 2020 | 1 | "six machine learning models, including Artificial Neural Network (ANN), Support Vector Machine (SVR), Classification and Regression Tree (CART), Bagging Regression Tree (BRT) …" | Indirecto (bending en caliente; árboles con buen desempeño, el mejor fue GPR) | Completo |
| Modelo gradient boosting | Schlang et al. 1999 | 1 | "neural networks always complement (but never replace) physical/analytical models." | Indirecto, **en contra** de un modelo puramente de datos | Completo |
| Validación agrupada por programa y temporal | Schlang et al. 1999 | 2 | "standard neural network methods, such as static mappings with MLP or RBF networks, failed due to process drift, the high dimension and strongly clustered nature of the relevant process data." | Indirecto (justifica validar por grupos y en el tiempo) | Completo |
| Validación agrupada por programa y temporal | Lee 2003 | 2 (PDF) | "This kind of learning is only effective when the series of same plate are rolled continuously" | Indirecto | Completo |
| Validación agrupada por programa y temporal | Li et al. 2020 | 5 | "the K-fold cross validation method was used and 1440 pairs of measured bending force data were divided into five subsets." | Contraejemplo: validación al azar, que infla el desempeño | Completo |
| Validación agrupada por programa y temporal | Roberts et al. 2017 (ya en la bibliografía) | — | Validación cruzada que respeta tiempo y grupos | Directo en método (no es nueva) | Ver VERIFICAR |
| Criterio de éxito (mejorar claramente a la línea base) | Schlang et al. 1999 | 4 | "Mean is the rms of a simple prediction of the mean value, roll the error of the analytical model without any correction" | Indirecto (comparar contra la media y contra el modelo sin corregir) | Completo |
| Criterio de éxito | Charlier et al. 2002 | 37 | "It can be seen that there is a more than 50 Tonnes decrease between the years 1996 and 1998." | Directo para la métrica (desviación del error del preset). El umbral "claramente" es una **decisión del equipo sin respaldo** | Completo |

---

## 3. Veredicto

**Hipótesis:** "con datos previos al Skinpass se puede anticipar Y mejor que con una referencia simple por
producto".

**El respaldo es débil.** Hay tres puntos sólidos y cuatro que pesan en contra.

**Lo que sí está respaldado:**

1. Y (real − preset) es una medida reconocida en la industria. Charlier et al. (2002) la llaman "pre-set
   computation error".
2. El preset se puede mejorar ajustándolo con características del rollo: espesor, ancho y dureza (Charlier et al.,
   2002, p. 36).
3. Corregir el error de un modelo de preset con datos es una práctica estándar (Schlang et al., 1999; Lee, 2003;
   Bai y Wang, 2011).

**Lo que pesa en contra:**

1. **Lo que mejora el preset son variables del producto** (espesor, ancho, dureza), que la línea base por producto
   ya captura.
2. **La causa principal de la corrección es la planeza de entrada**, que no se mide (Charlier et al., 2002, pp. 31,
   45). La corona solo la refleja en parte, y para las ondas de orilla tras enfriar no importa (Yoshida, 1984,
   p. 212).
3. **Las temperaturas solo tienen respaldo indirecto.** El mecanismo de Yoshida depende de diferencias de
   temperatura a lo ancho, que nuestros datos no tienen.
4. **El aprendizaje que funciona en planta es secuencial.** Se adapta con los rollos recientes, la "forma del día"
   (Schlang et al., 1999, p. 3). Esto concuerda con nuestro hallazgo de que Y varía más entre programas que entre
   productos.

Por eso, un R² bajo (~7 % contra ~3 % de la línea base) es **compatible** con lo que reporta esta literatura. Ninguna
fuente da una cifra comparable, así que no se puede decir que sea "lo esperado".

### Alternativas propuestas

| | A. Corrección adaptativa con rollos recientes | B. Recalibrar la tabla de presets | C. Ligar el error del preset con su costo |
|---|---|---|---|
| **Pregunta** | ¿El Y de los últimos rollos del mismo programa o rodillo anticipa el Y del siguiente rollo mejor que la media por producto? | ¿El preset tiene un sesgo sistemático (Y promedio ≠ 0) por producto y dimensión, que se pueda corregir? | ¿Un error del preset más grande (\|Y\|) se asocia con un tramo de transición más largo o con más defectos en la punta? |
| **Respaldo** | Schlang et al. 1999 (pp. 2–3, adaptación en línea); Lee 2003 (aprendizaje de corto plazo); Bai y Wang 2011 (coeficiente adaptativo) | Charlier et al. 2002 (p. 36, regresión CB = CBo + …; p. 37, error del preset) | Charlier et al. 2002 (pp. 36–37: preset lejano → transición más larga); Ogasahara et al. 2020 (p. 2886: el setup define la punta) |
| **Datos que ya hay** | Y, programa del Skinpass, fecha, rodillo de trabajo, producto | Y, preset, producto, dimensión, mes | Y por rollo; defectos del Skinpass, si están por rollo |
| **Datos que faltan** | Orden exacto de los rollos dentro del programa (hora) | Ninguno crítico; conviene saber cómo se fija hoy el preset | Largo de la transición y planeza en la punta (las señales de 25 Hz son de 2026 y no ligan con 2025) |
| **Para qué le sirve a la empresa** | Una corrección automática del preset entre rollos | Ajustes concretos a la receta, con su incertidumbre | Ponerle valor (tiempo, reprocesos) a un preset más preciso |
| **Riesgo de que sea "solo una regla"** | Alto: es un promedio móvil. Pero eso mismo es lo que usa la industria, y compararlo con una línea base honesta es útil. | Alto: es una tabla de consulta. Su valor está en mostrar dónde la receta está sesgada. | Bajo como regla, pero alto riesgo de no tener los datos. |

---

## 4. Fuentes nuevas

| Clave | Fuente | Licencia | DOI / URL | ¿PDF en `referencias/`? | Leído |
|---|---|---|---|---|---|
| `charlier2002` | Charlier, Detry, Morgan et al. (2002). *Shape and metallurgical control in skin pass rolling of hot-rolled coil*. EUR 20080 EN, Comisión Europea | "© European Communities, 2002. Reproduction is authorised provided the source is acknowledged." (p. 4 del PDF) | ISBN 92-894-2199-1; https://op.europa.eu/en/publication-detail/-/publication/163a0472-167e-4075-92e2-3aa4c6149f68 | Sí: `Charlier-2002-ShapeMetallurgicalControlSkinPass.pdf` | Completo (texto principal, pp. 15–46; apéndices hojeados) |
| `yoshida1984` | Yoshida (1984). Analysis of flatness of hot rolled steel strip after cooling. *Trans. ISIJ* 24(3), 212–220 | J-STAGE: "JOURNAL OPEN ACCESS", CC BY-NC-ND 4.0, © ISIJ. El PDF no imprime la licencia; se tomó de la página del artículo | 10.2355/isijinternational1966.24.212 | Sí (ya estaba) | Completo |
| `schneeweis2020` | Schneeweis, Berger, Mathweis (2020). Advancement of skin pass rolling. *Tecnol. Metal. Mater. Miner.* 17(2), 131–136 | CC BY (impreso en p. 131) | 10.4322/2176-1523.20202222 | Sí (ya estaba) | Completo |
| `ogasahara2020` | Ogasahara et al. (2020). Dynamic control of flatness and elongation of the strip in a skin pass mill. *ISIJ Int.* 60(12), 2886–2895 | CC BY-NC-ND 4.0 (impreso en p. 2886) | 10.2355/isijinternational.ISIJINT-2020-147 | Sí: `Ogasahara-2020-DynamicControlFlatnessElongationSkinPass.pdf` | Completo |
| `li2020` | Li, Luan, Wu (2020). A comparative assessment of six machine learning models for prediction of bending force in hot strip rolling process. *Metals* 10(5), 685 | CC BY 4.0 | 10.3390/met10050685 | Sí: `Li-2020-MLBendingForceHotStrip.pdf` | Completo |
| `hwang2020` | Hwang, Jo, Kim, Hwang (2020). Hybrid model of mathematical and neural network formulations for rolling force and temperature prediction in hot rolling processes. *IEEE Access* 8, 153123–153133 | CC BY 4.0 | 10.1109/ACCESS.2020.3016725 | Sí: `Hwang-2020-HybridModelRollingForceTemperature.pdf` | Completo |
| `xue2024` | Xue, Fei (2024). Multi-objective optimization of low-alloy hot-rolled strip cooling process based on gray correlation analysis. *Metals* 14(2), 246 | CC BY 4.0 | 10.3390/met14020246 | Sí: `Xue-2024-CoolingProcessResidualStress.pdf` | Completo en resumen e introducción (cuerpo hojeado) |
| `schlang1999` | Schlang, Feldkeller, Lang, Poppe, Runkler (1999). Neural computation in steel industry. *Proc. European Control Conference (ECC 99)*, Karlsruhe, pp. 2922–2927 | **No declarada.** Copia en un sitio universitario; no se copió a `referencias/` | https://www.dcs.gla.ac.uk/mac/MaynoothSummerSchool/TrespSteel.pdf | No (licencia no clara) | Completo |
| `lee2003` | Lee (2003). A study on the improvement of thickness accuracy in a plate mill. *ICCAS 2003*, Gyeongju | **No declarada** (alojado en KoreaScience); no se copió | https://koreascience.kr/article/CFKO200333239336608.pdf | No (licencia no clara) | Completo (5 páginas) |
| `bai2011` | Bai, Wang (2011). Adaptive learning of bending force presetting model in a six-high cold rolling mill. *Adv. Mater. Res.* 291–294, 601–605 | De pago | 10.4028/www.scientific.net/AMR.291-294.601 | No | Resumen (vía Crossref) |

**Encontradas pero no leídas (no se citan en este documento ni en la bibliografía):**

- Wu et al. (2023), *Ironmaking & Steelmaking* 50(11), 1668–1682, DOI 10.1080/03019233.2023.2218777. Es un preset
  de bending en frío con regresión simbólica. Solo se vio el título.
- Aoe et al. (2021), *Materials Transactions* 62(8), 1168–1176. Trata el desplazamiento lateral de la lámina en el
  temple por mala planeza de entrada. Solo se vio el resumen en la búsqueda.
- Spooner (1975), tesis doctoral del Imperial College (deflexión de rodillos y control de forma), de acceso abierto.
  No se abrió.
- Milne y Xie (2023), arXiv 2307.03723: aprendizaje automático para la rugosidad en el temple. Se abrió; no es
  relevante para el bending.

**Nota sobre el texto de Schneeweis et al. (2020).** La primera oración de su resumen ("With increasing demands from
customers to provide flat strip with tighter tolerances on material properties") coincide palabra por palabra con
el inicio del resumen de Charlier et al. (2002, contraportada). Conviene saberlo al citarlos juntos.

> **Nota (revisión independiente, 27-nov-2026).** La "fórmula física" que se probó en la etapa 2 (regresión lineal con
> ancho, carga por ancho, diámetro y corona del rodillo y corona de la lámina) es una **adaptación del equipo** a partir
> de la lista de variables de Schneeweis et al. (2020, p. 133). No es una fórmula publicada por los autores.

---

## 5. Respaldo de las alternativas propuestas (verificado el 27-nov-2026)

Cada cita de esta tabla se buscó en el texto completo de la fuente y aparece literalmente ahí. Las páginas de Charlier
y Ogasahara son las impresas; las de Schlang y Lee son las del PDF. Bai y Wang (2011) es de pago: solo se leyó el resumen.
"Indirecto" = la fuente habla de la misma idea en otro laminador o en otra variable.

| Decisión | Fuente | Página | Qué dice exactamente | Respaldo |
|---|---|---|---|---|
| Estudiar el error del preset de bending | Charlier et al. 2002 | 36 | "The further the pre-set bending value is from the steady-state value (which assures a correct flatness on average), then the longer the control system takes to settle." | Directo (Skinpass) |
| Estudiar el error del preset de bending | Charlier et al. 2002 | 35 | "the optimum work-roll-bending set-up at the beginning of each coil is difficult to determine and so a small shape defect is normally present after processing on the head end." | Directo |
| Corregir el preset con lo que acaba de pasar en el laminador | Schlang et al. 1999 | 1 | "The models describe the technical process adequately, though, of course, never exactly. Because of this, a post-calculation is performed, which compensates for the error by continuously adapting the models to the living technical process." | Indirecto (laminador en caliente; fuerza, temperatura y ancho) |
| Por qué importa la tanda (programa) y no solo el producto | Schlang et al. 1999 | 3 | "Undetermined or hidden influence parameters, such as wear, have an essential influence on the rolling mill process. Online adaptation accounts for this “form of the day” as well as for novel control situations (new products)." | Indirecto |
| Usar un promedio suavizado de las piezas recientes | Lee 2003 | 1 | "A conventional method for the learning was to compensate the model with a simple corrective term which is obtained from the exponential smoothing of a rolling force ratio." | Indirecto (laminador de placa; fuerza) |
| Aplicar la corrección dentro de una misma tanda | Lee 2003 | 2 | "This kind of learning is only effective when the series of same plate are rolled continuously" | Indirecto |
| Corregir el preset de **bending** con medido contra calculado | Bai y Wang 2011 | Resumen | "Adaptive learning coefficient of bending force presetting model is calculated by contrast between measured and model calculated actual bending force" | Directo en la variable (laminador en frío). **Solo resumen** |
| El modelo de bending de un Skinpass se adapta solo | Schneeweis et al. 2020 | 133 | "Bending model, considering strip width, actual line-load, roll diameters, roll crown, roll wear and incoming strip profile with auto adaption of strip profile" | Directo (Skinpass; descripción de diseño, sin datos) |
| Comparar contra referencias sencillas (media, sin corrección, con y sin adaptación) | Schlang et al. 1999 | 4 | "Mean is the rms of a simple prediction of the mean value, roll the error of the analytical model without any correction, linReg the result for correction with a linear regression" | Directo en el método de evaluación |
| Consigna de fuerza según producto | Charlier et al. 2002 | 25 | "Figure 20 shows the influence of an increase of 5% of the yield stress (…) on the modelled force: an average increase of 15-20% was calculated for the force" | Directo (Skinpass) |
| Tabla por grado, ancho y espesor | Charlier et al. 2002 | 27 | "A working point was defined by a set of primary data - these were the strip tensile strength (or steel grade), the strip width and the strip thickness." | Directo |
| Tabla de fuerza por tamaño y composición | Lee 2003 | 1 | "The smoothed rolling force ratio is classified according to sizes and chemical components, and it is saved in a database for later use." | Indirecto (laminador de placa) |
| La consigna de fuerza debe estar centrada (real/calculado ≈ 1) | Charlier et al. 2002 | 25 | "the model was correctly centred (symmetrical distribution of the (predicted Force/measured Force) ratio around unity), but the scattering was relatively high, the average error of the prediction being as high as 14 %." | Directo |
| La fuerza del Skinpass es difícil de calcular | Lenard 2014, cap. 12 | 1.ª página del capítulo | "the pronounced flattening of the work roll, which, if neglected or not accounted for carefully, would introduce large errors in the predictions of the roll separating forces" | Directo |
| El cálculo de fuerza de un Skinpass depende del producto y se adapta | Schneeweis et al. 2020 | 133 | "Yield stress and thickness dependent non-linear line speed dependent roll force calculation with auto adaptation" | Directo (descripción de diseño) |
| Revisar recetas con preset inalcanzable | Charlier et al. 2002 | 27 | "the risk of saturation (bending effort > 400 tonnes) increases with the strip width, the tensile strength and the elongation." | Directo |
| Valor: tramo de transición más corto | Charlier et al. 2002 | 45 | "The main improvement was found in the decrease of the pre-set computation error and thus in the decrease of the length of the transient phase." | Directo |
| Valor: cuánto se acortó | Charlier et al. 2002 | 37 | "a slight decrease of about 10 metres is observed in the mean length of the transient phase between 1996 and 1998." | Directo |
| Valor: confianza del operador | Charlier et al. 2002 | 37 | "there has been an increase in automatic control bending from 70% in 1996 to 89% in 1998, indicating the confidence of the operators in the new system." | Directo |
| Valor: la consigna inicial define la punta del rollo | Ogasahara et al. 2020 | 2886 | "setup control, which sets the rolling conditions and manipulated variables (MVs) to achieve the desired flatness and elongation at the top end of the strip" | Directo (Skinpass) |
| Valor: el error de consigna deja un tramo fuera de control | Ogasahara et al. 2020 | 2887 | "rolling force manipulation is corrected sequentially to shorten the section out of the control range due to setup error" | Directo |
| **En contra:** menor error del preset no garantizó mejor planeza | Charlier et al. 2002 | 37 | "On average, the difference was greater in 1998 than in 1996, disclosing worse flatness results." | Directo, en contra |
| "3 rollos" y factor 0.67 de la regla | — | — | Lee (2003, p. 2) usa un promedio suavizado con un factor entre 0 y 1, pero no da estos valores | **Decisión del equipo sin respaldo** (salen de nuestros datos) |
| Valor en dinero | — | — | No se encontró ninguna fuente abierta | **Sin respaldo** |
