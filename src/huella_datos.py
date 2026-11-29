"""Verifica que los datos de entrada sean los mismos que usó el equipo, sin exponer su contenido.

Para cada archivo Excel registra: nombre, tamaño en bytes y huella SHA-256 (un código que cambia si
cambia un solo byte del archivo y del que no se puede recuperar el contenido). La referencia está en
``outputs/tablas/huella_datos_esperada.csv`` (versionada); las filas por archivo se guardan al construir
el caché y se comparan también.

    python -m src.huella_datos            # compara contra la referencia
    python -m src.huella_datos --guardar  # (solo el equipo) regenera la referencia
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import pandas as pd

from .config import CACHE_DIR, DATA_DIR, FILE_GLOB, SKP_DIR, SKP_GLOB, TABLAS_DIR

ESPERADA = TABLAS_DIR / "huella_datos_esperada.csv"
HUELLA_CACHE = CACHE_DIR / "huella_cache.json"


def _sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for bloque in iter(lambda: f.read(1 << 20), b""):
            h.update(bloque)
    return h.hexdigest()


def huellas() -> pd.DataFrame:
    filas = []
    for fuente, carpeta, patron in [("MC4", DATA_DIR, FILE_GLOB), ("SKP", SKP_DIR, SKP_GLOB)]:
        for p in sorted(Path(carpeta).glob(patron)):
            if p.name.startswith("~$"):
                continue
            filas.append({"fuente": fuente, "archivo": p.name, "bytes": p.stat().st_size, "sha256": _sha256(p)})
    return pd.DataFrame(filas, columns=["fuente", "archivo", "bytes", "sha256"])


def filas_por_archivo() -> pd.DataFrame:
    """Renglones por archivo según el caché (se llama después de construirlo)."""
    out = []
    for nombre, col in [("mc4_crudo.parquet", "archivo"), ("skp_crudo.parquet", "archivo_skp")]:
        f = CACHE_DIR / nombre
        if f.exists():
            out.append(pd.read_parquet(f, columns=[col])[col].value_counts().rename_axis("archivo").rename("filas"))
    return pd.concat(out).reset_index() if out else pd.DataFrame(columns=["archivo", "filas"])


def comparar(actual: pd.DataFrame, esperada: pd.DataFrame) -> list[str]:
    problemas = []
    e, a = esperada.set_index("archivo"), actual.set_index("archivo")
    for f in sorted(set(e.index) - set(a.index)):
        problemas.append(f"falta el archivo: {f}")
    for f in sorted(set(a.index) - set(e.index)):
        problemas.append(f"archivo que no estaba en la referencia: {f}")
    for f in sorted(set(e.index) & set(a.index)):
        if e.at[f, "sha256"] != a.at[f, "sha256"]:
            problemas.append(f"contenido distinto (huella no coincide): {f}")
        if "filas" in e.columns and "filas" in a.columns and pd.notna(e.at[f, "filas"]) and pd.notna(a.at[f, "filas"]) \
                and int(e.at[f, "filas"]) != int(a.at[f, "filas"]):
            problemas.append(f"número de filas distinto en {f}: {int(a.at[f, 'filas'])} vs {int(e.at[f, 'filas'])}")
    return problemas


def preparar_cache(actual: pd.DataFrame) -> None:
    """Borra el caché si se construyó con otros datos u otra versión de pandas (evita cachés incompatibles)."""
    clave = {"pandas": pd.__version__, "sha256": sorted(actual["sha256"])}
    if HUELLA_CACHE.exists() and json.loads(HUELLA_CACHE.read_text(encoding="utf-8")) == clave:
        return
    for f in ["mc4_crudo.parquet", "skp_crudo.parquet", "pred_v2.parquet"]:
        (CACHE_DIR / f).unlink(missing_ok=True)
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    HUELLA_CACHE.write_text(json.dumps(clave), encoding="utf-8")
    print("→ caché reiniciado (datos o versión de pandas distintos): la primera lectura de los Excel tarda más")


def verificar(estricto: bool = True) -> pd.DataFrame:
    actual = huellas()
    if actual.empty:
        sys.exit(f"No encontré los Excel. MC4: {DATA_DIR} · SKP: {SKP_DIR}. Ver README, sección 'Dónde están los datos'.")
    print(f"→ {len(actual)} archivos de datos encontrados ({(actual['fuente'] == 'MC4').sum()} MC4, "
          f"{(actual['fuente'] == 'SKP').sum()} Skinpass)")
    if ESPERADA.exists():
        problemas = comparar(actual, pd.read_csv(ESPERADA))
        if problemas:
            print("\n".join("   ✗ " + p for p in problemas))
            if estricto:
                sys.exit("Los datos no son los mismos que usó el equipo. Use --permitir-datos-distintos para correr de todos modos.")
        else:
            print("→ huellas de los datos: coinciden con la referencia del equipo")
    return actual


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--guardar", action="store_true")
    args = ap.parse_args()
    if args.guardar:
        h = huellas().merge(filas_por_archivo(), on="archivo", how="left")
        h.to_csv(ESPERADA, index=False)
        print(f"→ referencia guardada en {ESPERADA} ({len(h)} archivos)")
    else:
        actual = huellas().merge(filas_por_archivo(), on="archivo", how="left")
        p = comparar(actual, pd.read_csv(ESPERADA))
        print("\n".join(p) if p else "Coinciden nombres, filas y huellas de todos los archivos.")


if __name__ == "__main__":
    main()
