# Revisión de literatura: pregunta integrada (molino caliente → Skinpass)

Fecha: 27-nov-2026. Complementa `docs/literatura_bending.md` (no lo repite ni lo modifica).

**La pregunta.** ¿Lo que se sabe de un rollo cuando sale del molino caliente (producto, dimensión, corona, cuña,
temperatura de enrollado dentro o fuera de tolerancia) explica lo que pasa después en el Skinpass: (a) qué tan lejos
queda el bending real de su preset y (b) los defectos que anota el inspector, que son sobre todo de enrollado?

**Resultado preliminar del equipo.** La condición de salida del molino caliente **no** se nota en los defectos del
Skinpass. Lo que más pesa es la tanda de producción (programa), más que el producto.

**Cómo se hizo.** Solo se buscó con términos técnicos generales (sin nombres de empresa, planta ni datos). Solo se
cita lo que se abrió. Cada cita se copió del texto de la fuente y se volvió a buscar ahí palabra por palabra. Cuando
no se encontró respaldo, se dice.

---

## 1. Resumen: qué dice la literatura en cada punto

1. **Corona y cuña → enrollado y forma.** Para la **cuña** y la **mala planeza** sí hay respaldo: hacen que la lámina
   se vaya de lado dentro del Skinpass, y eso termina en mal enrollado y marcas de superficie (Aoe 2021; Charlier
   2002). Para la **corona** como causa de defectos de enrollado no se encontró ninguna fuente abierta.
2. **Temperatura de enrollado.** No se encontró ninguna fuente abierta nueva. Se queda lo que ya estaba (Yoshida 1984;
   Xue y Fei 2024): respaldo indirecto, por la planeza al enfriar. Sobre óxido o resistencia: sin respaldo leído.
3. **De dónde vienen los defectos de enrollado.** Lo que se leyó los explica sobre todo por **la línea**: la tensión
   al enrollar, la fricción entre vueltas, el mandril y el guiado (Dai 2024; Charlier 2002). El material de entrada
   aparece como causa secundaria, a través del desvío lateral (punto 1).
4. **Usar lo que anota el inspector.** Evita usar etiquetas que salen de una regla hecha con las mismas variables
   (Kaufman 2012). Pero tiene un costo: los inspectores se equivocan, sobre todo dejan pasar defectos, y más cuando
   los defectos son raros (See 2012). Eso puede esconder efectos pequeños.
5. **La tanda pesa más que el producto.** Hay respaldo indirecto de que el estado de los rodillos cambia a lo largo de
   una campaña y afecta el perfil (Yamaguchi 2016; Schlang 1999, ya verificado). No se encontró ninguna fuente que
   compare cuánto varía entre tandas contra cuánto varía entre productos: eso es un hallazgo de nuestros datos.
6. **Reportar un resultado nulo.** Respaldo directo: no encontrar efecto no prueba que no exista; lo correcto es fijar
   antes el efecto más chico que importaría y mostrar que el intervalo de confianza queda dentro (Lakens 2017).
7. **Modelo lineal de probabilidad con efectos fijos y defecto raro (5–6 %).** Respaldo directo: con menos de 25 % de
   casos positivos funciona mejor que la regresión logística con efectos fijos (Timoneda 2021). Con matices: las
   celdas sin ningún defecto también entran en el cálculo y hay que interpretar el coeficiente con cuidado (Beck 2018).
8. **Umbrales (cuña de 1 %, 10 % más alto de corona).** No se buscó más. Son convenciones del equipo; lo que se
   respalda es mover los cortes y mostrar que el resultado no cambia (Steegen 2016, ya en la bibliografía).

---

## 2. Tabla de decisiones

"Leído": **completo** = todo el texto; **parcial** = solo las partes que se indican; **resumen** = solo el resumen.
Las páginas son las impresas, salvo donde dice "PDF".

| Decisión | Fuente | Página | Qué dice exactamente | Respaldo | Leído |
|---|---|---|---|---|---|
| 1. La mala planeza del rollo caliente causa problemas dentro del Skinpass | Aoe et al. 2021 | 1168 | "Poor flatness of a hot-rolled strip causes lateral movement of the strip during the temper rolling process." | **Directo** para el desvío lateral; indirecto para el defecto de enrollado | Parcial (resumen, introducción, final de la sección 3, conclusiones) |
| 1. La cuña de entrada causa desvío lateral en el Skinpass | Aoe et al. 2021 | 1174 (PDF p. 7) | "Asymmetry error factors such as the entry wedge cause lateral movement. As mentioned above, this type of error cannot be ignored even if good operation is maintained in an actual temper rolling line." | **Directo** (simulación, no datos de planta) | Parcial |
| 1. Matiz: el efecto de la cuña depende de la tensión de la línea | Aoe et al. 2021 | 1174 (PDF p. 7) | "The entry unit tensions of 9.8 MPa and 19.6 MPa cause lateral movement to diverge and converge, respectively." | Directo, **matiza**: con tensión suficiente el desvío se corrige solo | Parcial |
| 1. La asimetría de espesor y la planeza sacan la lámina del centro en el Skinpass | Charlier et al. 2002 | 38 | "the strip sometimes left the central axis, moving drive or operator side, due to asymmetries in the strip thickness (edge), flatness defect or hydraulic capsules, roll misalignment etc. These poor strip-guiding problems gave rise to productivity losses, strip surface defects and sometimes even strip failure." | **Directo** (Skinpass). Mezcla causas del material y de la línea | Completo |
| 1. El desvío lateral termina en mal enrollado | Charlier et al. 2002 | 41 | "It was sometimes necessary to rethread the strip into the skin pass mill in order to recoil correctly." | **Directo** | Completo |
| 1. La cuña casi no se ha estudiado en modelos de forma | Charlier et al. 2002 | 32 | "The strip profile in the model is assumed to be symmetrical, which makes it impossible to model strip with a wedge profile." | Indirecto | Completo |
| 1. La corona causa defectos de enrollado (telescopio, vueltas flojas, bobina abombada) | — | — | No se encontró ninguna fuente abierta que lo diga para lámina de acero. En la búsqueda solo salieron patentes y páginas comerciales, que no se abrieron | **Sin respaldo** | — |
| 1. En contra (ya estaba) | Yoshida 1984 | 212 | Ver `docs/literatura_bending.md`, sección 2: las ondas de orilla no dependen del perfil de espesor | En contra (no se volvió a abrir aquí) | — |
| 2. Temperatura de enrollado → planeza | Yoshida 1984; Xue y Fei 2024 | — | Ver `docs/literatura_bending.md`, sección 2 | Indirecto (no se volvió a abrir aquí) | — |
| 2. Temperatura de enrollado → óxido o variación de resistencia | — | — | No se encontró ninguna fuente abierta nueva sobre temperatura de **enrollado**. Se abrió Han et al. 2019, pero trata la temperatura de **laminación** y no sirve | **Sin respaldo** nuevo | — |
| 3. Los defectos de enrollado dependen de los esfuerzos dentro de la bobina | Dai et al. 2024 | 1037 | "The stress state inside the coil directly determines whether defects will occur, such as surface quality damage caused by sliding between adjacent layers, collapse after unloading, and plastic deformation of the inner layers and sleeve caused by excessive radial stress." | Indirecto (lámina en frío) | Parcial (resumen, introducción, sección de resultados) |
| 3. Esos esfuerzos los fija la línea: tensión, fricción y doblado | Dai et al. 2024 | 1045 (PDF p. 9) | "the circumferential stress during the coiling process is balanced with the influence of coiling tension, interlayer friction, and strip bending." | Indirecto. Apunta a **la línea**, no al material de entrada | Parcial |
| 3. El mandril del enrollador cambia la tensión a lo ancho | Charlier et al. 2002 | 18 | "A survey of the mill was carried out which showed that there was movement in the recoiler mandrel as the coil build up which would effect the cross-width tension in the strip." | Directo en el equipo (Skinpass); indirecto para el defecto: lo dicen al hablar del medidor de forma | Completo |
| 3. La tensión de salida es un ajuste de la línea | Charlier et al. 2002 | 38 | "This high tension is necessary for guiding the strip (the line is 17 metres long), for a good stressometer measurement and also for improving the skin passed flatness." | Directo (Skinpass) | Completo |
| 3. El Skinpass es donde se corrige la forma de la bobina | Aoe et al. 2021 | 1168 | "The temper rolling process of hot-rolled strips is the final rolling step to improve the flatness of the strips and shape slippage of the coiled strips." | Directo: el enrollado final es resultado del propio Skinpass | Parcial |
| 3. Causas de "tensión de enrollado" y "rollo mal enrollado" en un Skinpass, con datos de planta | — | — | No se encontró ninguna fuente abierta | **Sin respaldo** | — |
| 4. No usar como resultado una etiqueta hecha con una regla sobre las mismas variables | Kaufman et al. 2012 | 15:1 (PDF p. 1) | "leakage is the introduction of information about the data mining target that should not be legitimately available to mine from." | Indirecto (define la fuga; no habla de etiquetas de calidad) | Parcial (pp. 1 y 3) |
| 4. Variables que "delatan" el resultado | Kaufman et al. 2012 | 15:3 (PDF p. 3) | "giveaway attributes that predict the target because they are downstream in the data collection process." | Indirecto | Parcial |
| 4. Matiz: el inspector se equivoca | See 2012 | 15 | "error rates of 20% to 30% are frequently quoted in the inspection literature across multiple types of inspection tasks (Drury & Fox, 1975)." | Directo, **en contra** de tomar la anotación como verdad exacta | Parcial (resumen, pp. 15–16 y 28) |
| 4. Matiz: el error típico es dejar pasar defectos | See 2012 | 16 | "they are more likely to be omissions (missing a defect) rather than commissive errors (false alarms—flagging a good item as defective) (Wiener, 1984)." | Directo, **en contra**: el conteo de defectos queda por debajo del real | Parcial |
| 4. Matiz: con defectos raros el inspector acierta menos | See 2012 | 28 | "Multiple studies have demonstrated that inspection accuracy suffers as the defect rate decreases." | Directo, **en contra** (nuestro defecto es raro: 5–6 %) | Parcial |
| 5. El estado de los rodillos cambia durante la campaña y afecta el perfil | Yamaguchi et al. 2016 | 2243 | "Conventionally, hot rolling of steel sheet has been according to a coffin schedule in order to avoid the influence of thermal crown and wear of the work rolls (WR) on the strip thickness profile." | Indirecto (molino caliente) | Parcial (resumen, introducción, sección 3.1, cierre) |
| 5. La variación dentro de la campaña depende de cómo se opera | Yamaguchi et al. 2016 | 2243 | "as the stroke increases, the standard deviation of thermal crown during the campaign increases." | Indirecto (simulación) | Parcial |
| 5. Cada campaña es distinta | Yamaguchi et al. 2016 | 2249 (PDF p. 7) | "in actual hot rolling, the strip width, rolling time, cooling time and rolling length are random during a rolling campaign." | Indirecto | Parcial |
| 5. Desgaste y "forma del día" | Schlang et al. 1999 | 3 (PDF) | Ver `docs/literatura_bending.md`, sección 5 | Indirecto (ya verificado) | — |
| 5. La variación entre tandas es **mayor** que entre productos | — | — | No se encontró ninguna fuente abierta que compare las dos. Es un resultado de nuestros datos | **Sin respaldo** en la literatura | — |
| 6. No encontrar efecto no prueba que no exista | Lakens 2017 | Copia del autor, PDF p. 3 | "It is not possible to conclude there is no effect when p > α" | **Directo** | Parcial (copia del autor, pp. 2–6 y 12–13; frase confirmada en la versión publicada) |
| 6. Nunca se puede probar un efecto exactamente cero | Lakens 2017 | Copia del autor, PDF p. 3 | "It is statistically impossible to support the hypothesis that a true effect size is exactly zero." | **Directo** | Parcial (frase confirmada en la versión publicada) |
| 6. Fijar el efecto más chico que importa y descartar efectos mayores | Lakens 2017 | Copia del autor, PDF p. 2 | "an upper and lower equivalence bound is specified based on the smallest effect size of interest. The TOST procedure can be used to statistically reject the presence of effects large enough to be considered worthwhile." | **Directo** | Parcial |
| 6. Se puede hacer con el intervalo de confianza de 90 % | Lakens 2017 | Copia del autor, PDF p. 6 | "To conclude equivalence (Scenario A), the 90% confidence interval around the observed mean difference should exclude the ΔL and ΔU values of -0.5 and 0.5" | **Directo** | Parcial |
| 6. El tamaño de efecto "que importa" lo tiene que fijar el equipo | Lakens 2017 | Copia del autor, PDF p. 5 | "there are often no specific theoretical limitations on how small effects are predicted to be (Morey & Lakens, under review), nor cost-benefit boundaries of when effects are too small to be practically meaningful." | Directo en el método. El valor que elija el equipo: **decisión del equipo sin respaldo** | Parcial |
| 7. Modelo lineal de probabilidad con efectos fijos y resultado raro | Timoneda 2021 | 1 | "the LPM with fixed effects produces more accurate estimates and predicted probabilities than maximum likelihood specifications when the dependent variable has less than 25 percent of ones." | **Directo** (simulaciones; datos de ciencias sociales) | Parcial (resumen, introducción, conclusión) |
| 7. Mismo punto, en la conclusión | Timoneda 2021 | 11 | "The LPMFE is the best choice when dealing with rare events or infrequent data among the alternatives analyzed in this article, but the linearity assumption it imposes may not be always justified." | **Directo**, con advertencia | Parcial |
| 7. Debilidades conocidas del modelo lineal | Timoneda 2021 | 1 | "The deficiencies of the LPM, on the other hand, are equally well-known: heteroskedasticity, predicted probabilities outside the 0–1 range, and the imposed linearity assumption." | Matiz (pide errores robustos; el equipo ya usa errores agrupados) | Parcial |
| 7. Matiz: el coeficiente mezcla grupos con y sin defectos | Beck 2018 (preprint) | PDF p. 2 | "OLS yields a perhaps odd linear combination of the estimates for the units with and without variation in the dependent variable, and so the coefficient estimates must be carefully interpreted." | **Matiz / en contra** | Parcial (resumen y pasajes del preprint) |
| 7. Matiz: las "probabilidades" pueden salir de 0–1 | Beck 2018 (preprint) | PDF p. 6 | "Of course these “probabilities” need not be between zero and one, and this specification suffers from all the standard issues related to the linear probability model in general." | Matiz | Parcial |
| 8. Mover los cortes para ver si el resultado cambia | Steegen et al. 2016 | — | Ya está en la bibliografía; sin PDF y no se abrió aquí | Directo en método (pendiente de cotejo humano) | — |
| 8. Cuña de 1 % y 10 % más alto de corona como cortes | — | — | No se buscó respaldo | **Decisión del equipo sin respaldo** | — |

---

## 3. Qué apoya y qué contradice el resultado preliminar

**A favor de "el molino caliente no se nota en los defectos del Skinpass".**

- Lo leído atribuye los defectos de enrollado sobre todo a la línea: tensión, fricción entre vueltas, mandril y
  guiado (Dai 2024, p. 1037 y 1045; Charlier 2002, pp. 18 y 38). Eso va con que pese más la tanda que el producto.
- En Aoe 2021 (p. 1174) la cuña solo causa problemas cuando la tensión de entrada es baja. En Charlier 2002 (p. 41),
  después de instalar un control automático, los paros por desvío bajaron a un porcentaje muy bajo. Una línea bien
  controlada puede borrar el efecto del material.

**En contra, o que obliga a ser cautos.**

- Aoe 2021 y Charlier 2002 dicen claramente que la mala planeza y la asimetría de espesor del rollo caliente **sí**
  causan desvío lateral, mal enrollado y marcas en el Skinpass. La literatura esperaría ver algo, al menos para la
  cuña. Un resultado nulo aquí es informativo, pero hay que reportarlo como "no mayor que X", no como "no existe"
  (Lakens 2017).
- El inspector deja pasar defectos, y más cuando son raros (See 2012, pp. 15, 16 y 28). Eso empuja cualquier
  asociación hacia cero. Parte del resultado nulo puede ser ruido de medición.
- En el modelo lineal con efectos fijos, las celdas sin ningún defecto también cuentan (Beck 2018, p. 2 del PDF). Con
  un defecto de 5–6 % y celdas de producto × dimensión × mes, muchas celdas pueden estar en ese caso. Conviene
  reportar cuántas son y repetir el cálculo solo con las celdas que tienen al menos un defecto.

---

## 4. Fuentes nuevas

| Clave | Fuente | Licencia | DOI / URL | ¿PDF en `referencias/`? | Leído |
|---|---|---|---|---|---|
| `aoe2021` | Aoe, Kitamura, Ogasahara, Miyake (2021). Development of strip lateral movement simulator for temper rolling. *Materials Transactions* 62(8), 1168–1176 | Acceso libre en J-STAGE. El PDF dice "©2021 The Japan Society for Technology of Plasticity"; no declara licencia de redistribución | 10.2320/matertrans.P-M2021832 | No (licencia no clara) | Parcial |
| `dai2024` | Dai, Liang, Qiu, Xiao (2024). Efficient finite element simulation of cold rolled strip coiling process considering additional contact deformation between layers. *ISIJ International* 64(6), 1037–1046 | CC BY 4.0 (impresa en p. 1037) | 10.2355/isijinternational.ISIJINT-2023-405 | Sí: `Dai-2024-FESimulationStripCoiling.pdf` | Parcial |
| `yamaguchi2016` | Yamaguchi, Tateno, Nakata (2016). Numerical analysis of thermal expansion of rolls with equivalent heat transfer model on circumference. *ISIJ International* 56(12), 2243–2249 | Acceso libre en J-STAGE. El PDF solo dice "© 2016 ISIJ"; no se comprobó la licencia en la página | 10.2355/isijinternational.ISIJINT-2016-173 | No (licencia no comprobada) | Parcial |
| `see2012` | See (2012). *Visual inspection: a review of the literature*. Sandia Report SAND2012-8590, Sandia National Laboratories | Informe público: "Approved for public release; further dissemination unlimited." (portada) | https://www.osti.gov/servlets/purl/1055636 | Sí: `See-2012-VisualInspectionReview.pdf` | Parcial |
| `lakens2017` | Lakens (2017). Equivalence tests: a practical primer for t tests, correlations, and meta-analyses. *Social Psychological and Personality Science* 8(4), 355–362 | Acceso abierto. La página de PubMed Central (PMC5502906) indica licencia Creative Commons Attribution; falta que una persona confirme la versión. Se leyó la copia del autor (OSF), que no imprime licencia | 10.1177/1948550617697177; copia del autor: https://osf.io/97gpc | No (no se pudo bajar el PDF publicado) | Parcial |
| `timoneda2021` | Timoneda (2021). Estimating group fixed effects in panel data with a binary dependent variable: how the LPM outperforms logistic regression in rare events data. *Social Science Research* 93, 102486 | De pago ("© 2020 Elsevier Inc. All rights reserved"). Se leyó la copia en la página personal del autor | 10.1016/j.ssresearch.2020.102486 | No | Parcial |
| `beck2018` | Beck (2018). Estimating grouped data models with a binary dependent variable and fixed effects: what are the issues? Preprint arXiv:1809.06505 | Preprint en arXiv (se puede leer; no se asume permiso de redistribución) | https://arxiv.org/abs/1809.06505 | No | Parcial |

**Fuentes que ya estaban y de las que se usaron pasajes nuevos:** Charlier et al. 2002 (pp. 18, 32, 38 y 41) y
Kaufman et al. 2012 (pp. 15:1 y 15:3), las dos con PDF en `referencias/`.

**Encontradas pero no leídas (no se citan ni se agregaron a la bibliografía):**

- Dos trabajos de la Universidad de Wollongong sobre crestas en el perfil del rollo caliente que causan pandeo en la
  bobina de lámina en frío ("ridge buckle"). Serían el mejor respaldo para "perfil → defecto en la bobina", pero la
  página rechazó la descarga. Solo se vio el título.
- Una tesis sobre cómo reducir defectos de enrollado en una planta de aluminio (repositorio universitario). El enlace
  no abrió.
- Han et al. (2019), *Materials Research* 22(5), DOI 10.1590/1980-5373-MR-2019-0083, CC BY. Se abrió: trata la
  temperatura de laminación y el óxido, no la temperatura de enrollado. No se usa.
- La versión publicada de Beck en *Political Analysis* (2020) y un trabajo de Cook, Hays y Franzese sobre eventos
  raros con efectos fijos. Solo se vieron en los resultados de búsqueda.
- Patentes y páginas comerciales sobre telescopio y tensión de enrollado. No se abrieron y no se citan.

**Notas para quien revise.**

- De Lakens (2017) se leyó la copia del autor ("In press"); las páginas son las de ese PDF. Las frases de la p. 3 se
  confirmaron en el texto publicado (PubMed Central). La versión publicada puede abreviar "confidence interval" como
  "CI".
- Las páginas 1174 (Aoe), 1045 (Dai) y 2249 (Yamaguchi) se calcularon contando desde la primera página del artículo;
  la página del PDF va entre paréntesis.
- De Beck se leyó el preprint (versión 1, 21 páginas), no el artículo publicado.
