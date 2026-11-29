# Reto Ternium · Entrega final — MC4 → Skinpass de Pesquería

Artículo final (revista elegida: *Journal of Manufacturing Systems*) y su análisis reproducible. Liga, rollo por
rollo, los datos de producción 2025 del **Molino Caliente 4 de Pesquería (MC4_PSQ)** con los del **Skinpass de
Pesquería (SKP_PSQ)** y pregunta: en los rollos que el MC4 envió al Skinpass en 2025, ¿cuánto de la condición con
que llega el rollo y de lo que el Skinpass tiene que corregir depende del producto, y cuánto de la dimensión y de la
tanda? ¿Y qué registros de calidad del MC4 y del Skinpass miden algo del rollo?

> **Confidencialidad.** Los datos están cubiertos por el acuerdo con Ternium y **nunca se suben al repositorio**
> (ver `.gitignore`). Este repo solo contiene código, figuras y tablas agregadas (sin identificadores de rollo, de
> equipo, de clientes ni de usuarios) y el artículo. Las señales de 2026 no se usan en ningún análisis.

## Reproducir todo con un solo comando

### Paso a paso

**1. Instalar Python 3.13** (la versión verificada; está en `.python-version`). macOS y Windows: instalador de
python.org. Linux: el gestor de paquetes (`sudo apt install python3.13 python3.13-venv`) o `pyenv`.

**2. Copiar los datos** (no vienen en el repo, son confidenciales). Ponga las dos carpetas **dentro** del repo:

```
ternium-matacanes/
  data_molino_prev/          ← los 24 archivos  MC4_PSQ <Mes> <días> 2025.xlsx
  ResumenProduccionSKP/      ← los 12 archivos  SKP_PSQ <Mes> 2025.xlsx
```

Si prefiere otra ubicación, defina las variables de la tabla de abajo.

**3. Crear el entorno e instalar las versiones exactas**

macOS / Linux:
```bash
cd ternium-matacanes
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Windows (PowerShell):
```powershell
cd ternium-matacanes
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

(`requirements-lock.txt` es la lista completa del entorno verificado en macOS, con las dependencias indirectas; sirve
de referencia. En Windows y Linux instale con `requirements.txt`.)

**4. Correr**
```bash
python -m src.reproducir --copia-notebooks
```

Lo primero que hace es verificar que los 36 Excel son los mismos que usó el equipo: nombres, tamaño y una huella
SHA-256 por archivo, comparados contra `outputs/tablas/huella_datos_esperada.csv`. Ese archivo no contiene datos.
Si algo no coincide, se detiene y dice qué archivo es distinto. La verificación se puede repetir sola, con el conteo de
filas por archivo, con `python -m src.huella_datos`.

**Tiempo:** unos 22 minutos la primera vez, medido en macOS en una copia limpia. En esa corrida lee los Excel y deja un
caché en `outputs/cache/`, ignorado por git. Las siguientes son más rápidas, pero no se midieron. El notebook 11 toma unos
6 minutos. El notebook 14, agregado después de esa medición, tarda menos de un minuto.

**Resultados esperados:**
- `→ 631 macros en articulo/generado/cifras.tex`, al final, sin errores.
- Las tablas de `outputs/tablas/` sin cambios contra git, salvo diferencias en el decimal 14 o 15.
- Los PDF de las figuras pueden cambiar de bytes (fecha interna) sin cambiar el contenido.
- `outputs/tablas/prediccion_v2_veredicto.json` con `"exito": true` y `"mejora_MAE_agrupada_kN": 4.18`.

### Opciones

| Opción | Qué hace |
|---|---|
| `--copia-notebooks` | guarda los notebooks ejecutados en `outputs/notebooks_ejecutados/` y no reescribe los de `notebooks/` (recomendado) |
| `--sin-v2` | omite los notebooks 11–13 y usa sus tablas ya guardadas en `outputs/tablas/` |
| `--pdf` | además compila `articulo/main.pdf` con `latexmk` (requiere una distribución de LaTeX con `elsarticle`) |
| `--todo` | además re-ejecuta los notebooks 01–06 de la Entrega I |
| `--solo-articulo` | no re-ejecuta notebooks; solo regenera macros, sincroniza `articulo/` y (con `--pdf`) compila |
| `--permitir-datos-distintos` | corre aunque las huellas de los datos no coincidan (los resultados ya no serán los del artículo) |

`python -m src.reproducir` ejecuta los notebooks 07–14 en orden y regenera **todas las figuras y tablas del artículo**,
incluida la tabla completa de contrastes. Después convierte cada cifra del texto en una macro LaTeX
(`articulo/generado/cifras.tex`) y copia figuras y tablas a `articulo/`. Los notebooks 07–13 hacen los análisis y guardan
sus tablas en `outputs/tablas/`; el notebook 14 no estima nada: arma con esas tablas las figuras, las tablas y las
cifras del artículo.

**De dónde sale cada figura y tabla del artículo** (todas las arma `notebooks/14_articulo_final.ipynb`):

| En el artículo | Archivo en `articulo/` | Análisis que la alimenta |
|---|---|---|
| Fig. 1, diagrama | `figuras/diagrama_causal.pdf` | `src/diagramas_final.py` |
| Tabla 1, variables y sus papeles | escrita en `secciones/03_metodologia.tex` | — |
| Fig. 2, producto, dimensión y tanda | `figuras/fig_n1_descomposicion.pdf` | notebooks 08 y 13 |
| Fig. 3, condición de llegada y Skinpass | `figuras/fig_n2_contrastes.pdf` | notebook 12 |
| Fig. 4, auditoría de etiquetas | `figuras/fig_n3_auditoria.pdf` | notebook 13 |
| Fig. 5, registros por mes | `figuras/fig_n4_registro_mensual.pdf` | notebook 12 |
| Apéndice C: mapa del proceso, soporte y población | `figuras/mapa_proceso.pdf`, `generado/tabla_soporte_niveles.tex`, `generado/tabla_poblacion.tex` | notebooks 07, 08, 12 y 13 |
| Apéndice D: comprobaciones y modelo predictivo | `generado/tabla_prediccion.tex` | notebooks 09, 10, 11 y 12 |
| Apéndices E y F: medidas secundarias, auditoría completa y contrastes | `generado/tabla_llegada_secundarias.tex`, `tabla_auditoria.tex`, `tabla_contrastes_resumen.tex` | notebooks 08–13 |

Las tablas del diccionario, de preguntas y de supuestos (apéndices A y B) están escritas en el texto. La tabla completa
de contrastes examinados es `outputs/tablas/contrastes_completos.csv`. Las figuras `fig_r1` a `fig_r5` son de la versión
anterior de la pregunta; se siguen generando, pero el artículo ya no las usa. `articulo/secciones/` es la versión
compacta del artículo (seis figuras y tablas en el cuerpo; los apéndices van antes de las referencias).

Comprobaciones agregadas en la última revisión (bitácora v2.6, todas *post hoc*) y la tabla que deja cada una:

| Comprobación | Tabla en `outputs/tablas/` | Notebook |
|---|---|---|
| Valor de robustez con el t de mínimos cuadrados | `sensibilidad_cinelli_hazlett.csv` | 09 |
| Baja de \|Y\| al sumar una fracción de la mediana al preset | `experimento_curva_recentrado.csv` | 10 |
| Errores agrupados por las dos tandas a la vez | `integrada_dos_agrupaciones.csv` | 12 |
| Calibración de la regla de paro por simulación | `experimento_regla_paro.csv` | 12 |
| Defectos de inspector por periodo | `integrada_periodo.json` | 12 |

### Errores comunes

| Mensaje | Causa y solución |
|---|---|
| `No encontré los Excel…` o `No encontré archivos 'MC4_PSQ *.xlsx'` | Las carpetas no están donde se buscan. Revise el paso 2 o defina `TERNIUM_DATA_DIR` / `TERNIUM_SKP_DIR` |
| `contenido distinto (huella no coincide)` | Ese Excel no es el original (se abrió y se guardó, o es otra versión). Pida la copia original |
| `TypeError: boolean value of NA is ambiguous` | Caché de una versión anterior de pandas. El comando ya lo detecta y lo reinicia; si persiste, borre `outputs/cache/` |
| `ModuleNotFoundError` | No se activó el entorno (paso 3) o falta `pip install -r requirements.txt` |
| Windows: `Activate.ps1 cannot be loaded` | Ejecute `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` una vez |
| `No such kernel named python3` | `python -m ipykernel install --user --name python3` dentro del entorno |

### Windows, Linux y macOS

El comando es el mismo en los tres sistemas. Para que no dependa del sistema operativo:

- todas las rutas se arman con `pathlib` y no hay comandos de consola propios de un sistema;
- todos los archivos de texto se leen y se escriben en UTF-8 de forma explícita, y el comando ejecuta los notebooks en
  modo UTF-8 (en Windows, la codificación por defecto es otra y rompería los acentos);
- los Excel se leen en un orden fijo (por periodo), no en el orden que entrega el sistema de archivos;
- las figuras se generan sin abrir ventanas, y `.gitattributes` fija los finales de línea para que las tablas
  regeneradas no aparezcan como cambiadas en Windows;
- las semillas están fijas y las versiones de las librerías, clavadas en `requirements.txt`.

**Qué se probó:** macOS (Python 3.13.1), en una copia limpia con un entorno nuevo, y la corrida completa con la
codificación del sistema puesta en ASCII, que es más estricta que la de Windows. **Qué no se probó:** una máquina con
Windows o con Linux. Si en alguno de ellos una tabla difiere, debería ser solo en el decimal 14 o 15.

### Dónde están los datos

Sin tocar código, por variables de entorno o por carpetas:

| Fuente | Variable de entorno | Carpetas que se buscan si no se define |
|---|---|---|
| 24 archivos quincenales `MC4_PSQ *.xlsx` | `TERNIUM_DATA_DIR` | `data/`, `data_molino_prev/` o `../data_molino_prev/` |
| 12 archivos mensuales `SKP_PSQ *.xlsx` | `TERNIUM_SKP_DIR` | `ResumenProduccionSKP/` o `../ResumenProduccionSKP/` |

Las semillas están fijas (`src/config.py`, `SEMILLA = 20251115`). Ninguna regla de depuración borra rollos en
silencio: cada exclusión se cuenta (`outputs/tablas/poblacion_pasos.csv`) y se compara contra los incluidos
(`comparacion_exclusiones.csv`).

## Plan de análisis

`docs/plan_de_analisis.md` fija resultado, exposiciones, conjunto de ajuste, unidad de análisis, exclusiones,
anclajes de validación y criterios de refutación **antes** de la estimación principal. Todo cambio posterior está en
su bitácora, con fecha y motivo.

## Estructura

```
notebooks/
  01–06  Entrega I (inmersión en los datos del MC4)
  07_union_mc4_skinpass.ipynb               unión MC4 ↔ Skinpass, población paso a paso, exclusiones, supuestos S1–S6
  08_soporte_y_resultado_principal.ipynb    soporte, descomposición, asociación corona → Y, heterogeneidad (figs. R1–R3)
  09_validacion_y_robustez.ipynb            control negativo, signo físico, R1–R9, programa vs periodo, Cinelli–Hazlett (fig. R4)
  10_modelo_predictivo.ipynb                gradient boosting vs línea base, validación agrupada y temporal (fig. R5),
                                            volumen del experimento y tabla completa de contrastes
  11_prediccion_v2.ipynb                    predicción v2: filtro "¿es una regla?", bloques de variables nuevas,
                                            modelo principal, fallas por producto y traducción para Ternium
  12_pregunta_integrada.ipynb              ¿lo que se sabe del rollo al salir del MC4 explica la corrección de bending
                                            y los defectos del Skinpass? (criterios de la Entrega I; plan, 8.G)
  13_llegada_auditoria_logistica.ipynb      condición de llegada por producto, dimensión y tanda; auditoría de
                                            etiquetas con árboles poco profundos; comprobación logística (plan, 8.H)
  14_articulo_final.ipynb                   arma las figuras, tablas y cifras del artículo con lo anterior; tabla
                                            completa de contrastes (no estima nada nuevo; bitácora v2.3)
src/
  config.py            rutas configurables y semilla
  carga.py, depuracion.py, poblacion.py, calidad.py      MC4 (Entrega I)
  skinpass.py          lectura del Skinpass, agregación por rollo, unión y pasos de población
  inferencia.py        descomposición con línea base por permutación, regresión con efectos fijos y errores
                       agrupados, curva por deciles, sensibilidad de Cinelli y Hazlett
  resultados.py        soporte, resultado principal, heterogeneidad, validación y robustez
  prediccion.py        modelo predictivo y línea base
  prediccion_v2.py     predicción v2 (plan, bitácora v2.0)
  huella_datos.py      verificación de los datos (nombres, filas, SHA-256)
  pregunta_integrada.py  pregunta integrada MC4 → Skinpass (plan, bitácora v2.1)
  auditoria_modelos.py   descomposición de la llegada, árboles de auditoría y logística (bitácora v2.2)
  contrastes.py        tabla completa de contrastes
  articulo_final.py    cifras, figuras y tablas del artículo final (bitácora v2.3)
  diagramas_final.py   mapa del proceso y diagrama del artículo
  figuras_articulo.py  figuras de la versión anterior de la pregunta (ya no están en el artículo)
  reproducir.py        el comando único
outputs/
  figuras/articulo/    figuras del artículo (PDF + PNG)
  tablas/              tablas agregadas, cifras.json y contrastes_completos.csv
articulo/              LaTeX (elsarticle, JMS): main.tex, secciones/, referencias.bib, figuras/, generado/
docs/plan_de_analisis.md                               plan de análisis y bitácora de cambios
docs/metodos_y_modelos.md                              qué herramienta se usó para cada hallazgo y por qué
docs/pregunta_integrada.md                             hallazgos de la pregunta integrada, con su respaldo
docs/literatura_bending.md, literatura_pregunta_integrada.md   literatura revisada, con página y cita textual
docs/revision_independiente.md, revision_pregunta_integrada.md, revision_metodos.md   revisiones independientes
```

## Overleaf

La carpeta `articulo/` es autocontenida: después de `python -m src.reproducir`, se puede comprimir y subir tal cual a
Overleaf (compilador pdfLaTeX). Si se edita el texto en Overleaf, las cifras siguen saliendo de
`generado/cifras.tex`; para actualizarlas basta con volver a correr el comando y subir esa carpeta.
`articulo/main.pdf` es el PDF compilado: hay que volver a compilarlo y reemplazarlo cada vez que cambie el texto.

Para compilar sin Overleaf basta una distribución con pdfLaTeX y la clase `elsarticle` (por ejemplo TinyTeX), desde
`articulo/`: `pdflatex main`, `bibtex main`, `pdflatex main`, `pdflatex main`. La primera hoja del PDF son los
aspectos destacados (*highlights*), sin número de página, como pide la revista; el artículo empieza en la siguiente.

## Versión del artículo

La versión del código que corresponde al artículo entregado tiene la etiqueta `articulo-final`:
`git checkout articulo-final`.
