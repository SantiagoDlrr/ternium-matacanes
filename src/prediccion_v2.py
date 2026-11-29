"""Predicción v2 (plan, sección 8.F y bitácora v2.0): ¿lo nuevo anticipa Y mejor que una receta por producto?

Lo nuevo respecto a 8.E (``src/prediccion.py``): temperatura de acabado, rodillos del Skinpass
(diámetro y corona) y consignas de fuerza y tensión, además de una prueba previa de "¿es una regla?".

Todo se evalúa con ``GroupKFold`` (k = 5) por programa del Skinpass y con una partición temporal
(programas que empiezan en ene–ago → sep–nov). Ninguna entrada se mide durante o después del Skinpass:
el bending real, el preset de bending y la fuerza/tensión/elongación reales están prohibidos.
"""
from __future__ import annotations

import itertools

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import GroupKFold

from .config import SEMILLA

# ----------------------------------------------------------------------------- variables
RODILLOS_SKP = {
    "rod_trab_diam": "Rodillo de Trabajo Diám. Entrada",
    "rod_trab_corona": "Rodillo de Trabajo Corona Entrada",
    "rod_par_diam": "Rodillo de Trabajo Pareja Diám. entrada",
    "rod_par_corona": "Rodillo de Trabajo Pareja Corona",
    "rod_apoyo_sup_diam": "Rodillo Apoyo Superior Diám.",
    "rod_apoyo_inf_diam": "Rodillo Apoyo Inferior Diám.",
}
CONSIGNAS_SKP = {
    "preset_fuerza": "Preset Fuerza [kN]",
    "preset_tension_back": "Back Preset Tensión [kN]",
    "preset_tension_front": "Front Preset Tensión [kN]",
}

BLOQUES = {
    "base": ["norma", "grado", "tipo", "dimension", "Espesor Objetivo", "Ancho Objetivo"],
    "corona": ["corona_rel_pct"],
    "t_enrollado": ["Temp Enrollado Real", "dev_te", "Temp Enrollado Obj", "te_fuera"],
    "t_acabado": ["Temp Acabado Real", "dev_ta", "Temp Acabado Obj", "ta_fuera"],
    "rodillos": list(RODILLOS_SKP),
    "consignas": list(CONSIGNAS_SKP) + ["carga_por_ancho"],
}
CATEGORICAS = ["norma", "grado", "tipo", "dimension"]
CONJUNTOS = {
    "base (norma, grado, dimensión)": ["base"],
    "+ corona": ["base", "corona"],
    "+ T. enrollado": ["base", "t_enrollado"],
    "+ T. acabado": ["base", "t_acabado"],
    "+ ambas temperaturas": ["base", "t_enrollado", "t_acabado"],
    "+ corona y temperaturas (MC4)": ["base", "corona", "t_enrollado", "t_acabado"],
    "+ rodillos del Skinpass": ["base", "corona", "t_enrollado", "t_acabado", "rodillos"],
    "+ consignas del Skinpass": ["base", "corona", "t_enrollado", "t_acabado", "consignas"],
    "completo": ["base", "corona", "t_enrollado", "t_acabado", "rodillos", "consignas"],
}
PROHIBIDAS = {"bend_real", "bend_preset", "y_corr", "fuerza_real", "tension_back_real", "tension_front_real",
              "elongacion", "programa_skp", "rodillo_trabajo", "mes", "mes_num"}
FIJOS = dict(learning_rate=0.05, max_leaf_nodes=31)
REJILLA = [dict(learning_rate=lr, max_leaf_nodes=h) for lr, h in itertools.product([0.05, 0.1], [15, 31])]
MIN_ROLLOS_CATEGORIA = 30
MIN_ROLLOS_PRODUCTO = 300


def columnas(bloques: list[str]) -> list[str]:
    cols = [c for b in bloques for c in BLOQUES[b]]
    assert not set(cols) & PROHIBIDAS, "entrada prohibida"
    return cols


# ----------------------------------------------------------------------------- datos
def variables_skinpass(s: pd.DataFrame) -> pd.DataFrame:
    """Por rollo MC4: rodillos de la primera pieza y consignas ponderadas por peso de pieza."""
    x = pd.DataFrame({"Material Salida": s["Material Entrada"].astype("string"),
                      "fecha": pd.to_datetime(s["Fecha Inicio"]),
                      "peso": pd.to_numeric(s["Peso"], errors="coerce")})
    for k, c in {**RODILLOS_SKP, **CONSIGNAS_SKP}.items():
        x[k] = pd.to_numeric(s[c], errors="coerce")
    x = x.sort_values(["Material Salida", "fecha"], kind="stable")
    g = x.groupby("Material Salida", sort=False)
    out = g[list(RODILLOS_SKP)].first()
    w = x["peso"].where(x["peso"] > 0)
    for k in CONSIGNAS_SKP:
        ok = x[k].notna() & w.notna()
        out[k] = ((x[k].where(ok) * w.where(ok)).groupby(x["Material Salida"], sort=False).sum(min_count=1)
                  / w.where(ok).groupby(x["Material Salida"], sort=False).sum(min_count=1))
    return out.reset_index()


def preparar(a: pd.DataFrame, s: pd.DataFrame) -> pd.DataFrame:
    """Población analítica (paso 4) + variables nuevas. No cambia ningún rollo ni el resultado Y."""
    d = a.merge(variables_skinpass(s), on="Material Salida", how="left", validate="one_to_one")
    d["norma"] = d["norma_l"].astype("string").fillna("¿sin norma?")
    d["grado"] = d["Grado"].astype("string").fillna("¿sin grado?")
    for c in ["Temp Acabado Real", "Temp Acabado Min", "Temp Acabado Max", "Temp Acabado Obj",
              "Temp Enrollado Real", "Temp Enrollado Min", "Temp Enrollado Max", "Temp Enrollado Obj"]:
        d[c] = pd.to_numeric(d[c], errors="coerce")
    d["dev_ta"] = d["Temp Acabado Real"] - d["Temp Acabado Obj"]
    # fuera de especificación: −1 debajo del mínimo, +1 encima del máximo, 0 dentro, NaN sin especificación
    for pref, nombre in [("Temp Enrollado", "te_fuera"), ("Temp Acabado", "ta_fuera")]:
        r, lo, hi = d[f"{pref} Real"], d[f"{pref} Min"], d[f"{pref} Max"]
        f = np.select([r < lo, r > hi], [-1.0, 1.0], 0.0)
        d[nombre] = np.where(lo.isna() | hi.isna() | r.isna(), np.nan, f)
    d["carga_por_ancho"] = d["preset_fuerza"] / d["Ancho Objetivo"]
    prog_ini = d.groupby("programa_skp")["fecha_skp"].transform("min")
    d["mes_prog"] = prog_ini.dt.month
    return d.reset_index(drop=True)


# ----------------------------------------------------------------------------- modelo
class Codificador:
    def __init__(self, cols: list[str]):
        self.cols = cols
        self.cat = [c for c in cols if c in CATEGORICAS]
        self.num = [c for c in cols if c not in CATEGORICAS]

    def fit(self, d):
        self.mapas = {}
        for c in self.cat:
            vc = d[c].value_counts()
            self.mapas[c] = {v: i for i, v in enumerate(vc[vc >= MIN_ROLLOS_CATEGORIA].index)}
        return self

    def transform(self, d):
        cols = [d[c].map(self.mapas[c]).fillna(len(self.mapas[c])).to_numpy(float) for c in self.cat]
        cols += [d[c].to_numpy(float) for c in self.num]
        return np.column_stack(cols)


def _hgb(n_cat: int, params: dict) -> HistGradientBoostingRegressor:
    return HistGradientBoostingRegressor(max_iter=300, min_samples_leaf=100, l2_regularization=1.0,
                                         random_state=SEMILLA, early_stopping=False,
                                         categorical_features=list(range(n_cat)) or None, **params)


def ajustar(tr, cols, objetivo="y_corr", buscar=False):
    mejor = FIJOS
    if buscar:
        puntajes = []
        for params in REJILLA:
            maes = []
            for i_tr, i_va in GroupKFold(n_splits=3).split(tr, groups=tr["programa_skp"]):
                cod = Codificador(cols).fit(tr.iloc[i_tr])
                m = _hgb(len(cod.cat), params).fit(cod.transform(tr.iloc[i_tr]), tr[objetivo].iloc[i_tr])
                maes.append(mean_absolute_error(tr[objetivo].iloc[i_va], m.predict(cod.transform(tr.iloc[i_va]))))
            puntajes.append(np.mean(maes))
        mejor = REJILLA[int(np.argmin(puntajes))]
    cod = Codificador(cols).fit(tr)
    m = _hgb(len(cod.cat), mejor).fit(cod.transform(tr), tr[objetivo])
    return (lambda te: m.predict(cod.transform(te))), mejor


def referencia(tr, te, claves, objetivo="y_corr"):
    """Media en entrenamiento por ``claves``; respaldo a producto y luego a la media global."""
    glob = tr[objetivo].mean()
    if not claves:
        return np.full(len(te), glob)
    med = tr.groupby(claves)[objetivo].mean()
    idx = pd.MultiIndex.from_frame(te[claves]) if len(claves) > 1 else te[claves[0]]
    p = pd.Series(med.reindex(idx).to_numpy(), index=te.index)
    if claves != ["producto"]:
        p = p.fillna(te["producto"].map(tr.groupby("producto")[objetivo].mean()))
    return p.fillna(glob).to_numpy()


def particiones(d):
    for k, (i_tr, i_te) in enumerate(GroupKFold(n_splits=5).split(d, groups=d["programa_skp"])):
        yield "agrupada", k + 1, i_tr, i_te
    yield "temporal", 1, np.where(d["mes_prog"] <= 8)[0], np.where(d["mes_prog"] >= 9)[0]


def _met(y, p):
    return {"MAE": mean_absolute_error(y, p), "RMSE": float(np.sqrt(mean_squared_error(y, p))), "R2": r2_score(y, p)}


REFERENCIAS = {"ref_global": [], "ref_producto": ["producto"], "ref_producto_dimension": ["producto", "dimension"]}


# ----------------------------------------------------------------------------- etapa 2: ¿regla?
def filtro_regla(d: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(a) Y ~ preset; (b) reconstrucción del preset; (c) modelo regla; (d) fórmula física. Validación agrupada."""
    filas, resumen = [], {}
    lin = LinearRegression().fit(d[["bend_preset"]], d["y_corr"])
    resumen["R2_Y_solo_preset_en_muestra"] = r2_score(d["y_corr"], lin.predict(d[["bend_preset"]]))
    resumen["pendiente_Y_sobre_preset"] = float(lin.coef_[0])
    resumen["corr_real_preset"] = float(d[["bend_real", "bend_preset"]].corr().iloc[0, 1])

    cols_mc4 = columnas(CONJUNTOS["+ corona y temperaturas (MC4)"])
    cols_full = columnas(CONJUNTOS["completo"])
    formula = ["Ancho Objetivo", "carga_por_ancho", "rod_trab_diam", "rod_trab_corona", "corona_rel_pct"]
    redondeo = d.assign(_f=(d["preset_fuerza"] / 10).round(), _tb=(d["preset_tension_back"] / 5).round(),
                        _tf=(d["preset_tension_front"] / 5).round())
    for k, (i_tr, i_te) in enumerate(GroupKFold(n_splits=5).split(d, groups=d["programa_skp"])):
        tr, te = d.iloc[i_tr], d.iloc[i_te]
        f = {"particion": k + 1}
        # (b) reconstrucción del preset con las entradas permitidas
        for nombre, cols in [("mc4", cols_mc4), ("completo", cols_full)]:
            pred, _ = ajustar(tr, cols, objetivo="bend_preset")
            p_tr, p_te = pred(tr), pred(te)
            f[f"preset_R2_{nombre}"] = r2_score(te["bend_preset"], p_te)
            f[f"preset_MAE_{nombre}"] = mean_absolute_error(te["bend_preset"], p_te)
            f[f"preset_exacto_10kN_{nombre}"] = float((np.abs(te["bend_preset"] - p_te) < 10).mean())
            # (c) modelo regla: Y desde el preset reconstruido (ajuste lineal en entrenamiento)
            rl = LinearRegression().fit(p_tr.reshape(-1, 1), tr["y_corr"])
            f[f"regla_R2_{nombre}"] = r2_score(te["y_corr"], rl.predict(p_te.reshape(-1, 1)))
            f[f"regla_MAE_{nombre}"] = mean_absolute_error(te["y_corr"], rl.predict(p_te.reshape(-1, 1)))
        # (b') tabla de búsqueda producto × dimensión × consignas redondeadas
        claves = ["producto", "dimension", "_f", "_tb", "_tf"]
        rtr, rte = redondeo.iloc[i_tr], redondeo.iloc[i_te]
        tab = rtr.groupby(claves)["bend_preset"].agg(["mean", "std", "size"])
        hit = pd.MultiIndex.from_frame(rte[claves]).isin(tab.index)
        p_tab = tab["mean"].reindex(pd.MultiIndex.from_frame(rte[claves])).to_numpy()
        f["tabla_cobertura"] = float(hit.mean())
        f["tabla_preset_exacto_10kN"] = float((np.abs(rte["bend_preset"].to_numpy() - p_tab) < 10)[hit].mean())
        # (d) fórmula física lineal (Schneeweis et al., 2020, p. 133)
        ok_tr, ok_te = tr[formula].notna().all(axis=1), te[formula].notna().all(axis=1)
        fl = LinearRegression().fit(tr.loc[ok_tr, formula], tr.loc[ok_tr, "y_corr"])
        p_f = np.full(len(te), tr["y_corr"].mean())
        p_f[ok_te.to_numpy()] = fl.predict(te.loc[ok_te, formula])
        f["formula_R2"] = r2_score(te["y_corr"], p_f)
        f["formula_MAE"] = mean_absolute_error(te["y_corr"], p_f)
        f["ref_pd_R2"] = r2_score(te["y_corr"], referencia(tr, te, ["producto", "dimension"]))
        filas.append(f)
    return pd.DataFrame(filas), pd.Series(resumen)


# ----------------------------------------------------------------------------- etapa 3: modelo
def evaluar_conjuntos(d: pd.DataFrame, conjuntos: dict = CONJUNTOS) -> tuple[pd.DataFrame, pd.DataFrame]:
    """MAE/RMSE/R² de cada referencia y de cada conjunto de variables, por partición.

    Devuelve también las predicciones fuera de muestra del conjunto ``completo`` (para el análisis por producto)."""
    filas, preds = [], []
    for esquema, k, i_tr, i_te in particiones(d):
        tr, te = d.iloc[i_tr], d.iloc[i_te]
        out = pd.DataFrame({"idx": te.index, "esquema": esquema, "particion": k})
        for nombre, claves in REFERENCIAS.items():
            p = referencia(tr, te, claves)
            filas.append({"esquema": esquema, "particion": k, "modelo": nombre, **_met(te["y_corr"], p)})
            out[nombre] = p
        for nombre, bloques in conjuntos.items():
            pred, _ = ajustar(tr, columnas(bloques))
            p = pred(te)
            filas.append({"esquema": esquema, "particion": k, "modelo": nombre, **_met(te["y_corr"], p)})
            out[nombre] = p
        preds.append(out)
    return pd.DataFrame(filas), pd.concat(preds, ignore_index=True)


def evaluar_principal(d: pd.DataFrame, bloques: list[str]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Modelo principal con búsqueda de hiperparámetros dentro de cada entrenamiento (como 8.E)."""
    filas, preds = [], []
    for esquema, k, i_tr, i_te in particiones(d):
        tr, te = d.iloc[i_tr], d.iloc[i_te]
        pred, params = ajustar(tr, columnas(bloques), buscar=True)
        p = pred(te)
        p_ref = referencia(tr, te, ["producto", "dimension"])
        p_glob = referencia(tr, te, [])
        filas.append({"esquema": esquema, "particion": k, "hiperparametros": str(params),
                      "rollos_prueba": len(te), "programas_prueba": te["programa_skp"].nunique(),
                      **{f"{m}_modelo": v for m, v in _met(te["y_corr"], p).items()},
                      **{f"{m}_ref_pd": v for m, v in _met(te["y_corr"], p_ref).items()}})
        preds.append(pd.DataFrame({"idx": te.index, "esquema": esquema, "particion": k, "pred_modelo": p,
                                   "pred_ref_pd": p_ref, "pred_ref_global": p_glob}))
    t = pd.DataFrame(filas)
    t["MAE_dif"] = t["MAE_modelo"] - t["MAE_ref_pd"]
    return t, pd.concat(preds, ignore_index=True)


def veredicto(t_principal: pd.DataFrame, filtro: pd.DataFrame, nombre_regla: str) -> dict:
    """Aplica literalmente los criterios de la bitácora v2.0."""
    g = t_principal[t_principal["esquema"] == "agrupada"]
    tm = t_principal[t_principal["esquema"] == "temporal"].iloc[0]
    ganancia = g["R2_modelo"].mean() - g["R2_ref_pd"].mean()
    g_regla = filtro[f"regla_R2_{nombre_regla}"].mean() - filtro["ref_pd_R2"].mean()
    g_form = filtro["formula_R2"].mean() - filtro["ref_pd_R2"].mean()
    es_regla = bool(ganancia > 0 and (g_regla >= 0.8 * ganancia or g_form >= 0.8 * ganancia))
    suficiente = bool(-g["MAE_dif"].mean() >= 3 and (g["MAE_dif"] < 0).all() and tm["MAE_dif"] < 0)
    return {"ganancia_R2_modelo": ganancia, "ganancia_R2_regla": g_regla, "ganancia_R2_formula": g_form,
            "mejora_MAE_agrupada_kN": -g["MAE_dif"].mean(), "particiones_que_mejoran": int((g["MAE_dif"] < 0).sum()),
            "mejora_MAE_temporal_kN": -tm["MAE_dif"], "es_regla": es_regla, "predice_suficiente": suficiente,
            "exito": (not es_regla) and suficiente}


def por_producto(d: pd.DataFrame, preds: pd.DataFrame) -> pd.DataFrame:
    p = preds[preds["esquema"] == "agrupada"].set_index("idx")
    x = d.loc[p.index, ["producto", "tipo", "y_corr", "programa_skp"]].join(p)
    x["e_mod"] = (x["y_corr"] - x["pred_modelo"]).abs()
    x["e_ref"] = (x["y_corr"] - x["pred_ref_pd"]).abs()
    g = x.groupby("producto")
    t = pd.DataFrame({"tipo": g["tipo"].first(), "rollos": g.size(), "programas": g["programa_skp"].nunique(),
                      "Y_media": g["y_corr"].mean(), "MAE_modelo": g["e_mod"].mean(), "MAE_ref_pd": g["e_ref"].mean()})
    t = t[t["rollos"] >= MIN_ROLLOS_PRODUCTO]
    t["MAE_dif"] = t["MAE_modelo"] - t["MAE_ref_pd"]
    return t.sort_values("MAE_dif", ascending=False).reset_index()


def traduccion(d: pd.DataFrame, preds: pd.DataFrame) -> pd.DataFrame:
    """|Y| fuera de muestra si el preset se hubiera corregido con cada predicción (validación agrupada).

    Corregir el preset en p kN deja una corrección residual Y − p, si el bending real no cambiara
    (supuesto fuerte: el lazo cerrado podría responder distinto)."""
    p = preds[preds["esquema"] == "agrupada"]
    assert len(p) == len(d)
    filas = []
    for k, sub in p.groupby("particion"):
        te = d.loc[sub["idx"]]
        tr = d.drop(index=sub["idx"])
        yy = te["y_corr"].to_numpy()
        med_g = tr["y_corr"].median()
        med_p = te["producto"].map(tr.groupby("producto")["y_corr"].median()).fillna(med_g).to_numpy()
        filas.append({"particion": k, "preset_vigente": np.abs(yy).mean(),
                      "recentrar_media_global": np.abs(yy - sub["pred_ref_global"]).mean(),
                      "recentrar_media_producto_dimension": np.abs(yy - sub["pred_ref_pd"]).mean(),
                      "recentrar_mediana_global": np.abs(yy - med_g).mean(),
                      "recentrar_mediana_producto": np.abs(yy - med_p).mean(),
                      "corregir_con_modelo": np.abs(yy - sub["pred_modelo"]).mean()})
    return pd.DataFrame(filas)
