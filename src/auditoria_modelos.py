"""Herramientas del módulo usadas en la pregunta del artículo (plan, sección 8.H; bitácora v2.2).

1. ``descomposicion_llegada``: de dónde vienen las diferencias en la condición con que llega el rollo
   (producto, dimensión, tanda del MC4).
2. ``auditar``: árbol de decisión poco profundo para preguntar "¿esta etiqueta es una regla sobre estas
   columnas?" (Kaufman et al., 2012). Si un árbol de profundidad 1 o 2 la reproduce casi por completo fuera
   de muestra, la etiqueta no agrega información a esas columnas.
3. ``logistica_pp``: regresión logística como comprobación de los contrastes de defectos; reporta la
   diferencia promedio de probabilidad en puntos porcentuales, con IC por remuestreo de programas.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score
from sklearn.model_selection import GroupKFold
from sklearn.tree import DecisionTreeClassifier, export_text

from . import inferencia as inf
from .config import SEMILLA
from .pregunta_integrada import defectos_por_tipo

MIN_ROLLOS_PRODUCTO = 300


# ----------------------------------------------------------------------------- 1. condición de llegada
LLEGADA = {"corona_rel_pct": "Corona relativa", "abs_cuna": "|Cuña relativa|",
           "dev_te": "Desviación de T. de enrollado", "mala_condicion_pct": "Mala condición (Entrega I)"}


def descomposicion_llegada(d: pd.DataFrame, n_perm: int = 100, n_boot: int = 200) -> pd.DataFrame:
    x = d.assign(prog_mc4=d["Programa"].astype("string"), mala_condicion_pct=d["mala_condicion"] * 100.0)
    filas = []
    for y in LLEGADA:
        t = inf.exceso_sobre_azar(x, y, ["tipo", "producto", "dimension", "prog_mc4"], grupo_boot="prog_mc4",
                                  n_perm=n_perm, n_boot=n_boot)
        filas.append(t.assign(resultado=y, orden="producto antes que dimensión"))
        t2 = inf.exceso_sobre_azar(x, y, ["tipo", "dimension", "producto", "prog_mc4"], grupo_boot=None, n_perm=n_perm)
        filas.append(t2.assign(resultado=y, orden="dimensión antes que producto"))
    return pd.concat(filas, ignore_index=True)


# ----------------------------------------------------------------------------- 2. auditoría con árboles
def preparar_auditoria(d: pd.DataFrame, defectos_mc4: pd.DataFrame, s: pd.DataFrame) -> pd.DataFrame:
    """Agrega a la tabla analítica las etiquetas y las columnas candidatas de cada caso."""
    x = d.copy()
    ids = x["Material Salida"].astype("string")
    x["prog_mc4"] = x["Programa"].astype("string")
    n_mc4 = defectos_mc4.groupby(defectos_mc4["Material Salida"].astype("string")).size()
    x["n_defectos_mc4"] = ids.map(n_mc4).fillna(0).astype(float)
    n_skp = defectos_por_tipo(s).groupby("mat").size()
    x["n_defectos_skp"] = ids.map(n_skp).fillna(0).astype(float)
    te = x["temp_enrollado_real_l"]
    for nombre, real, lo, hi in [("espesor", x["Espesor"], x["Espesor Mínimo"], x["Espesor Máximo"]),
                                 ("ancho", x["Ancho"], x["Ancho Mínimo"], x["Ancho Máximo"]),
                                 ("te", te, x["Temp Enrollado Min"], x["Temp Enrollado Max"]),
                                 ("ta", x["Temp Acabado Real"], x["Temp Acabado Min"], x["Temp Acabado Max"]),
                                 ("peso", x["Peso"], x["Peso Mínimo"], x["Peso Máximo"])]:
        real, lo, hi = (pd.to_numeric(v, errors="coerce") for v in (real, lo, hi))
        x[f"{nombre}_sobre_min"] = real - lo
        x[f"{nombre}_bajo_max"] = hi - real
    x["dia_del_año"] = x["fecha_skp"].dt.dayofyear.astype(float)
    x["retenido_skp"] = x["d_retenido"] / 100.0
    x["registro_tension"] = x["d_tension"] / 100.0
    return x


CASOS = [  # (clave, descripción, etiqueta, columnas candidatas, grupo de validación, profundidad)
    ("dictamen_mc4", "Dictamen RETENIDO del MC4", "retenido_mc4", ["n_defectos_mc4"], "prog_mc4", 1),
    ("def_espesor", "Defecto ESPESOR (+/-) del MC4", "def_espesor", ["espesor_sobre_min", "espesor_bajo_max"], "prog_mc4", 2),
    ("def_ancho", "Defecto ANCHO (+/-) del MC4", "def_ancho", ["ancho_sobre_min", "ancho_bajo_max"], "prog_mc4", 2),
    ("def_te_pm", "Defecto TEMP. DE ENROLLADO (+/-) del MC4", "def_te_pm", ["te_sobre_min", "te_bajo_max"], "prog_mc4", 2),
    ("def_ta_pm", "Defecto TEMP. DE ACABADO (+/-) del MC4", "def_ta_pm", ["ta_sobre_min", "ta_bajo_max"], "prog_mc4", 2),
    ("def_peso_mas", "Defecto PESO (+) del MC4", "def_peso_mas", ["peso_bajo_max"], "prog_mc4", 1),
    ("def_peso_menos", "Defecto PESO (-) del MC4", "def_peso_menos", ["peso_sobre_min"], "prog_mc4", 1),
    ("retenido_skp", "RETENIDO en el Skinpass", "retenido_skp", ["retenido_mc4", "trae_defecto_mc4", "n_defectos_skp"], "programa_skp", 2),
    ("registro_tension", "Registro TENSIÓN DE ENROLLADO (Skinpass)", "registro_tension", ["dia_del_año", "Espesor Objetivo"], "programa_skp", 2),
]


def _arbol(profundidad: int) -> DecisionTreeClassifier:
    return DecisionTreeClassifier(max_depth=profundidad, min_samples_leaf=50, class_weight="balanced", random_state=SEMILLA)


def auditar(x: pd.DataFrame, etiqueta: str, columnas: list[str], grupo: str, profundidad: int) -> dict:
    X = x[columnas].apply(pd.to_numeric, errors="coerce")
    ok = X.notna().all(axis=1) & x[etiqueta].notna()
    Xv, y = X[ok].to_numpy(float), x.loc[ok, etiqueta].astype(float).round().astype(int).to_numpy()
    g = x.loc[ok, grupo].astype("string").fillna("NA").to_numpy()
    pred = np.zeros(len(y), dtype=int)
    for tr, te in GroupKFold(n_splits=5).split(Xv, y, g):
        pred[te] = _arbol(profundidad).fit(Xv[tr], y[tr]).predict(Xv[te])
    p, r = precision_score(y, pred, zero_division=0), recall_score(y, pred, zero_division=0)
    regla = export_text(_arbol(profundidad).fit(Xv, y), feature_names=columnas, decimals=2)
    return {"rollos": int(len(y)), "pct_con_etiqueta": 100 * y.mean(), "precision": p, "exhaustividad": r,
            "F1": f1_score(y, pred, zero_division=0), "exactitud": accuracy_score(y, pred),
            "exactitud_clase_mayoritaria": max(y.mean(), 1 - y.mean()),
            "es_regla": bool(p >= 0.95 and r >= 0.95), "profundidad": profundidad, "regla_aprendida": regla}


def auditoria(x: pd.DataFrame) -> pd.DataFrame:
    filas = []
    for clave, descripcion, etiqueta, columnas, grupo, prof in CASOS:
        filas.append({"caso": clave, "etiqueta": descripcion, "columnas": " + ".join(columnas),
                      **auditar(x, etiqueta, columnas, grupo, prof)})
    return pd.DataFrame(filas)


# ----------------------------------------------------------------------------- 3. logística (comprobación)
def _matriz(x: pd.DataFrame, expos: list[str]) -> tuple[np.ndarray, list[str]]:
    vc = x["producto"].value_counts()
    prod = x["producto"].where(x["producto"].isin(vc[vc >= MIN_ROLLOS_PRODUCTO].index), "OTRO")
    cat = pd.get_dummies(pd.DataFrame({"producto": prod, "dimension": x["dimension"], "tipo": x["tipo"],
                                       "mes": x["fecha_skp"].dt.month.astype(str)}), drop_first=True, dtype=float)
    return np.column_stack([x[expos].to_numpy(float), cat.to_numpy()]), expos


def _dif_pp(X: np.ndarray, y: np.ndarray, k: int) -> np.ndarray:
    """Diferencia promedio de probabilidad (pp) al poner cada una de las primeras k columnas en 1 contra 0."""
    m = LogisticRegression(C=1e4, max_iter=3000).fit(X, y)
    out = np.zeros(k)
    for j in range(k):
        X1, X0 = X.copy(), X.copy()
        X1[:, j], X0[:, j] = 1.0, 0.0
        out[j] = 100 * (m.predict_proba(X1)[:, 1] - m.predict_proba(X0)[:, 1]).mean()
    return out


def logistica_pp(d: pd.DataFrame, y: str, expos: list[str], n_boot: int = 200) -> pd.DataFrame:
    x = d.dropna(subset=[y, *expos, "producto", "dimension", "tipo", "fecha_skp"]).reset_index(drop=True)
    X, _ = _matriz(x, expos)
    yv = (x[y] > 0).astype(int).to_numpy()
    est = _dif_pp(X, yv, len(expos))
    rng = np.random.default_rng(SEMILLA)
    g = pd.factorize(x["programa_skp"])[0]
    filas_por_g = pd.Series(np.arange(len(x))).groupby(g).apply(np.asarray).to_dict()
    boot = np.zeros((n_boot, len(expos)))
    for b in range(n_boot):
        idx = np.concatenate([filas_por_g[e] for e in rng.integers(0, len(filas_por_g), len(filas_por_g))])
        boot[b] = _dif_pp(X[idx], yv[idx], len(expos))
    return pd.DataFrame({"resultado": y, "exposicion": expos, "dif_pp": est, "ic_inf": np.quantile(boot, 0.025, axis=0),
                         "ic_sup": np.quantile(boot, 0.975, axis=0), "rollos": len(x), "replicas": n_boot})


# ----------------------------------------------------------------------------- post hoc (bitácora v2.2)
def auditoria_post_hoc(x: pd.DataFrame, defectos_mc4: pd.DataFrame, s: pd.DataFrame) -> pd.DataFrame:
    """Dictamen y retenido contra el número de defectos que traen su propio dictamen RETENIDO."""
    x = x.copy()
    ids = x["Material Salida"].astype("string")
    r = defectos_mc4[defectos_mc4["Dictamen"].astype("string").eq("RETENIDO")]
    x["n_defectos_mc4_retenidos"] = ids.map(r.groupby(r["Material Salida"].astype("string")).size()).fillna(0).astype(float)
    fil = []
    for i in range(1, 6):
        fil.append(pd.DataFrame({"mat": s["Material Entrada"].astype("string"), "defecto": s[f"Defecto ({i})"],
                                 "calidad": s[f"Calidad ({i})"].astype("string")}))
    q = pd.concat(fil, ignore_index=True).dropna(subset=["defecto"])
    q = q[q["calidad"].eq("RETENIDO")]
    x["n_defectos_skp_retenidos"] = ids.map(q.groupby("mat").size()).fillna(0).astype(float)
    casos = [("dictamen_mc4_b", "Dictamen RETENIDO del MC4", "retenido_mc4", ["n_defectos_mc4_retenidos"], "prog_mc4", 1),
             ("retenido_skp_b", "RETENIDO en el Skinpass", "retenido_skp", ["n_defectos_skp_retenidos"], "programa_skp", 1)]
    return pd.DataFrame([{"caso": c, "etiqueta": e, "columnas": " + ".join(cols), **auditar(x, y, cols, g, prof)}
                         for c, e, y, cols, g, prof in casos])


def desviacion_temperatura_por_producto(d: pd.DataFrame) -> dict:
    g = d.groupby("producto")["dev_te"]
    t = pd.DataFrame({"n": g.size(), "mediana": g.median()})
    t = t[t["n"] >= MIN_ROLLOS_PRODUCTO]
    dentro = d["dev_te"] - g.transform("median")
    return {"de_total": float(d["dev_te"].std()), "de_dentro_de_producto": float(dentro.std()),
            "cuantiles_dev_te": d["dev_te"].quantile([0.01, 0.25, 0.5, 0.75, 0.99]).round(1).tolist(),
            "productos_300": int(len(t)), "productos_con_mediana_abs_mayor_10": int((t["mediana"].abs() > 10).sum()),
            "mediana_min": float(t["mediana"].min()), "mediana_max": float(t["mediana"].max()),
            "pct_rollos_abs_dev_mayor_30": float(100 * (d["dev_te"].abs() > 30).mean())}
