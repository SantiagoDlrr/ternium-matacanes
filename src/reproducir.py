"""Un solo comando regenera todas las figuras y tablas del artículo final.

    python -m src.reproducir            # notebooks 07–14 + sincroniza articulo/
    python -m src.reproducir --todo     # además 01–06 (Entrega I)
    python -m src.reproducir --pdf      # además compila articulo/main.pdf (requiere LaTeX)
    python -m src.reproducir --solo-articulo   # solo sincroniza y compila, sin re-ejecutar notebooks
    python -m src.reproducir --sin-v2   # omite los notebooks 11–13 y usa sus tablas ya guardadas en outputs/tablas/
    python -m src.reproducir --copia-notebooks   # ejecuta copias en outputs/notebooks_ejecutados/ (no modifica notebooks/)

Pasos:
0. Verifica que los Excel sean los mismos que usó el equipo (nombre, tamaño y huella SHA-256; ver
   ``src/huella_datos.py``) y reinicia el caché si se construyó con otros datos u otra versión de pandas.
1. Ejecuta los notebooks en orden, en su lugar (las salidas agregadas quedan guardadas). El último,
   ``14_articulo_final``, arma las figuras, tablas y cifras del artículo con lo que guardaron los anteriores.
2. Convierte ``outputs/tablas/cifras.json`` en macros LaTeX (``articulo/generado/cifras.tex``):
   cada número del texto sale del código, no se copia a mano.
3. Copia las figuras (PDF) y las tablas LaTeX a ``articulo/`` para que la carpeta sea
   autocontenida (se puede subir tal cual a Overleaf).
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys

from .config import FIGURAS_DIR, REPO_ROOT, TABLAS_DIR

NB_DIR = REPO_ROOT / "notebooks"
ARTICULO = REPO_ROOT / "articulo"
NB_ENTREGA1 = ["01_carga_y_auditoria", "02_diccionario_y_poblacion", "03_fenomeno1_etiquetas_de_calidad",
               "04_fenomeno2_asignacion_de_consignas", "05_fenomeno6_calidad_del_dato", "06_pregunta_y_evidencia"]
NB_FINAL = ["07_union_mc4_skinpass", "08_soporte_y_resultado_principal", "09_validacion_y_robustez",
            "10_modelo_predictivo"]
NB_V2 = ["11_prediccion_v2", "12_pregunta_integrada", "13_llegada_auditoria_logistica"]
NB_ARTICULO = ["14_articulo_final"]
EJECUTADOS = REPO_ROOT / "outputs" / "notebooks_ejecutados"


def ejecutar(nombre: str, copia: bool = False) -> None:
    print(f"→ ejecutando {nombre}.ipynb", flush=True)
    destino = ["--inplace"] if not copia else ["--output-dir", str(EJECUTADOS)]
    # Mismo comportamiento en Windows, Linux y macOS: texto en UTF-8 y figuras sin ventana.
    entorno = {**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8", "MPLBACKEND": "Agg"}
    subprocess.run([sys.executable, "-m", "jupyter", "nbconvert", "--to", "notebook", "--execute", *destino,
                    "--ExecutePreprocessor.timeout=3600", "--ExecutePreprocessor.kernel_name=python3",
                    f"{nombre}.ipynb"], check=True, cwd=NB_DIR, env=entorno)


def _escapar(v: str) -> str:
    return (v.replace("\\", r"\textbackslash{}").replace("%", r"\%").replace("&", r"\&")
            .replace("#", r"\#").replace("_", r"\_"))


def macros() -> None:
    cifras = json.loads((TABLAS_DIR / "cifras.json").read_text(encoding="utf-8"))
    lineas = ["% Generado por python -m src.reproducir a partir de outputs/tablas/cifras.json. No editar a mano."]
    for k, v in sorted(cifras.items()):
        lineas.append(f"\\newcommand{{\\{k}}}{{{_escapar(v)}}}")
    destino = ARTICULO / "generado" / "cifras.tex"
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text("\n".join(lineas) + "\n", encoding="utf-8")
    print(f"→ {len(cifras)} macros en {destino.relative_to(REPO_ROOT)}")


def sincronizar() -> None:
    (ARTICULO / "figuras").mkdir(parents=True, exist_ok=True)
    (ARTICULO / "generado").mkdir(parents=True, exist_ok=True)
    n = 0
    for f in sorted((FIGURAS_DIR / "articulo").glob("*.pdf")):
        shutil.copy2(f, ARTICULO / "figuras" / f.name)
        n += 1
    for f in sorted(TABLAS_DIR.glob("tabla_*.tex")):
        shutil.copy2(f, ARTICULO / "generado" / f.name)
        n += 1
    print(f"→ {n} figuras y tablas copiadas a articulo/")


def compilar() -> None:
    print("→ compilando articulo/main.tex", flush=True)
    subprocess.run(["latexmk", "-pdf", "-interaction=nonstopmode", "-halt-on-error", "main.tex"],
                   check=True, cwd=ARTICULO, stdout=subprocess.DEVNULL)
    print(f"→ {ARTICULO / 'main.pdf'}")


def main() -> None:
    for flujo in (sys.stdout, sys.stderr):  # las flechas y los acentos no deben fallar en una consola de Windows
        if hasattr(flujo, "reconfigure"):
            flujo.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--todo", action="store_true", help="incluye los notebooks 01–06 de la Entrega I")
    ap.add_argument("--pdf", action="store_true", help="compila el artículo con latexmk")
    ap.add_argument("--solo-articulo", action="store_true", help="no re-ejecuta notebooks")
    ap.add_argument("--sin-v2", action="store_true", help="omite los notebooks 11–13 (usa sus tablas guardadas)")
    ap.add_argument("--copia-notebooks", action="store_true",
                    help="guarda los notebooks ejecutados en outputs/notebooks_ejecutados/ en lugar de reescribirlos")
    ap.add_argument("--permitir-datos-distintos", action="store_true",
                    help="corre aunque las huellas de los datos no coincidan con la referencia")
    args = ap.parse_args()
    if not args.solo_articulo:
        from .huella_datos import preparar_cache, verificar
        preparar_cache(verificar(estricto=not args.permitir_datos_distintos))
        cifras = TABLAS_DIR / "cifras.json"
        if cifras.exists():
            cifras.unlink()  # se regenera completo: ninguna cifra vieja sobrevive
        for nb in (NB_ENTREGA1 if args.todo else []) + NB_FINAL + ([] if args.sin_v2 else NB_V2) + NB_ARTICULO:
            ejecutar(nb, copia=args.copia_notebooks)
    macros()
    sincronizar()
    if args.pdf:
        compilar()


if __name__ == "__main__":
    main()
