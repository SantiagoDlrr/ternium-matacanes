"""Componente predictivo (plan, sección 8.E): ¿la información previa al Skinpass anticipa Y?

Un solo modelo de aprendizaje automático (``HistGradientBoostingRegressor``) contra una línea
base sencilla (media de Y por producto × dimensión en entrenamiento: lo que haría una receta por
producto), con la misma validación:

- ``GroupKFold`` (k = 5) por programa del Skinpass: ningún programa queda dividido;
- partición temporal: programas que empiezan en ene–ago (entrenamiento) contra sep–nov (prueba);
- ``KFold`` aleatorio, solo para mostrar cuánto infla el desempeño mezclar rollos de un programa.

El preset no entra (es componente de Y). Hiperparámetros: búsqueda pequeña con ``GroupKFold``
interno (k = 3) dentro de cada partición de entrenamiento. La importancia por permutación se
describe como "lo que usa el modelo para predecir", nunca como efecto (Shmueli, 2010).
"""
from __future__ import annotations

import itertools

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.inspection import permutation_importance
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import GroupKFold, KFold

from .config import SEMILLA

CATEGORICAS = ["producto", "dimension", "tipo"]
NUMERICAS = ["mes_num", "corona_rel_pct", "dev_te", "Espesor Objetivo", "Ancho Objetivo", "Temp Enrollado Obj"]
NOMBRES = {"producto": "Producto", "dimension": "Dimensión", "tipo": "Tipo de material", "mes_num": "Mes",
           "corona_rel_pct": "Corona relativa MC4", "dev_te": "Desv. T. enrollado",
           "Espesor Objetivo": "Espesor objetivo", "Ancho Objetivo": "Ancho objetivo",
           "Temp Enrollado Obj": "T. enrollado objetivo"}
REJILLA = [dict(learning_rate=lr, max_leaf_nodes=hojas) for lr, hojas in itertools.product([0.05, 0.1], [15, 31])]
MIN_ROLLOS_CATEGORIA = 30


def preparar(a: pd.DataFrame) -> pd.DataFrame:
    d = a.copy()
    d["mes_num"] = d["mes"].dt.month.astype(float)
    prog_ini = d.groupby("programa_skp")["fecha_skp"].transform("min")
    d["mes_prog"] = prog_ini.dt.month
    return d.reset_index(drop=True)


class Codificador:
    """Categorías a enteros, con las raras (< 30 rollos en entrenamiento) agrupadas en 'OTRO'."""

    def fit(self, d: pd.DataFrame):
        self.mapas = {}
        for c in CATEGORICAS:
            vc = d[c].value_counts()
            keep = vc[vc >= MIN_ROLLOS_CATEGORIA].index
            self.mapas[c] = {v: i for i, v in enumerate(keep)}
        return self

    def transform(self, d: pd.DataFrame) -> np.ndarray:
        cols = []
        for c in CATEGORICAS:
            mp = self.mapas[c]
            otro = len(mp)
            cols.append(d[c].map(mp).fillna(otro).to_numpy(float))
        for c in NUMERICAS:
            cols.append(d[c].to_numpy(float))
        return np.column_stack(cols)


def _modelo(params: dict) -> HistGradientBoostingRegressor:
    return HistGradientBoostingRegressor(
        max_iter=300, min_samples_leaf=100, l2_regularization=1.0, random_state=SEMILLA,
        categorical_features=list(range(len(CATEGORICAS))), early_stopping=False, **params)


def _ajustar(tr: pd.DataFrame, buscar: bool = True) -> tuple[HistGradientBoostingRegressor, Codificador, dict]:
    mejor = REJILLA[0]
    if buscar:
        puntajes = []
        gkf = GroupKFold(n_splits=3)
        for params in REJILLA:
            maes = []
            for i_tr, i_va in gkf.split(tr, groups=tr["programa_skp"]):
                cod = Codificador().fit(tr.iloc[i_tr])
                mdl = _modelo(params).fit(cod.transform(tr.iloc[i_tr]), tr["y_corr"].iloc[i_tr])
                maes.append(mean_absolute_error(tr["y_corr"].iloc[i_va], mdl.predict(cod.transform(tr.iloc[i_va]))))
            puntajes.append(np.mean(maes))
        mejor = REJILLA[int(np.argmin(puntajes))]
    cod = Codificador().fit(tr)
    mdl = _modelo(mejor).fit(cod.transform(tr), tr["y_corr"])
    return mdl, cod, mejor


def linea_base(tr: pd.DataFrame, te: pd.DataFrame) -> np.ndarray:
    """Media de Y por producto × dimensión en entrenamiento; si no existe, por producto; si no, global."""
    m_pd = tr.groupby(["producto", "dimension"])["y_corr"].mean()
    m_p = tr.groupby("producto")["y_corr"].mean()
    pred = pd.Series(m_pd.reindex(pd.MultiIndex.from_frame(te[["producto", "dimension"]])).to_numpy(), index=te.index)
    pred = pred.fillna(te["producto"].map(m_p)).fillna(tr["y_corr"].mean())
    return pred.to_numpy()


def _metricas(y, p) -> dict:
    return {"MAE": mean_absolute_error(y, p), "RMSE": np.sqrt(mean_squared_error(y, p)), "R2": r2_score(y, p)}


def _particiones(d: pd.DataFrame):
    gkf = GroupKFold(n_splits=5)
    for k, (i_tr, i_te) in enumerate(gkf.split(d, groups=d["programa_skp"])):
        yield "Agrupada por programa (GroupKFold)", k + 1, i_tr, i_te
    i_tr = np.where(d["mes_prog"] <= 8)[0]
    i_te = np.where(d["mes_prog"] >= 9)[0]
    yield "Temporal (ene–ago → sep–nov)", 1, i_tr, i_te
    kf = KFold(n_splits=5, shuffle=True, random_state=SEMILLA)
    for k, (i_tr, i_te) in enumerate(kf.split(d)):
        yield "Aleatoria (KFold; mezcla programas)", k + 1, i_tr, i_te


def evaluar(a: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Desempeño por partición (modelo y línea base) e importancia por permutación (partición temporal)."""
    d = preparar(a)
    filas, imp = [], None
    for esquema, k, i_tr, i_te in _particiones(d):
        tr, te = d.iloc[i_tr], d.iloc[i_te]
        mdl, cod, params = _ajustar(tr)
        p_m = mdl.predict(cod.transform(te))
        p_b = linea_base(tr, te)
        fila = {"esquema": esquema, "particion": k, "rollos_entrenamiento": len(tr), "rollos_prueba": len(te),
                "programas_prueba": te["programa_skp"].nunique(),
                "programas_en_ambos": len(set(tr["programa_skp"]) & set(te["programa_skp"])),
                "hiperparametros": str(params)}
        for nombre, p in [("modelo", p_m), ("linea_base", p_b)]:
            for met, v in _metricas(te["y_corr"], p).items():
                fila[f"{met}_{nombre}"] = v
        filas.append(fila)
        if esquema.startswith("Temporal"):
            X_te = cod.transform(te)
            r = permutation_importance(mdl, X_te, te["y_corr"], n_repeats=5, random_state=SEMILLA,
                                       scoring="neg_mean_absolute_error")
            imp = pd.DataFrame({"variable": [NOMBRES[c] for c in CATEGORICAS + NUMERICAS],
                                "aumento_MAE_kN": r.importances_mean, "de": r.importances_std}
                               ).sort_values("aumento_MAE_kN", ascending=False)
    t = pd.DataFrame(filas)
    for met in ["MAE", "RMSE", "R2"]:
        t[f"{met}_dif"] = t[f"{met}_modelo"] - t[f"{met}_linea_base"]
    return t, imp


def resumen(t: pd.DataFrame) -> pd.DataFrame:
    g = t.groupby("esquema", sort=False)
    out = g[["MAE_modelo", "MAE_linea_base", "MAE_dif", "RMSE_modelo", "RMSE_linea_base",
             "R2_modelo", "R2_linea_base", "R2_dif"]].agg(["mean", "std"])
    out.columns = [f"{a}_{b}" for a, b in out.columns]
    out["particiones"] = g.size()
    out["particiones_donde_modelo_mejora_MAE"] = g["MAE_dif"].apply(lambda s: int((s < 0).sum()))
    return out.reset_index()


# ----------------------------------------------------------------------------- experimento (bitácora v2.5, post hoc)
def sensibilidad_recentrado(d: pd.DataFrame, pendiente: float, n_splits: int = 5) -> pd.DataFrame:
    """|Y| fuera de muestra si al preset se le suma la mediana histórica de Y de su producto × dimensión.

    Dos escenarios: el bending real no cambia al mover el preset (Y pasa a Y − m), o lo sigue con la
    ``pendiente`` observada entre rollos (Y pasa a Y − (1 − pendiente)·m). Mismas particiones agrupadas
    por programa del Skinpass que el cálculo original del notebook 10.
    """
    from sklearn.model_selection import GroupKFold

    filas = []
    for k, (i_tr, i_te) in enumerate(GroupKFold(n_splits=n_splits).split(d, groups=d["programa_skp"])):
        tr, te = d.iloc[i_tr], d.iloc[i_te]
        med = tr.groupby(["producto", "dimension"])["y_corr"].median()
        m = pd.Series(med.reindex(pd.MultiIndex.from_frame(te[["producto", "dimension"]])).to_numpy(), index=te.index)
        m = m.fillna(tr["y_corr"].median())
        filas.append({"particion": k + 1, "receta_vigente": te["y_corr"].abs().mean(),
                      "real_no_cambia": (te["y_corr"] - m).abs().mean(),
                      "real_sigue_al_preset": (te["y_corr"] - (1 - pendiente) * m).abs().mean()})
    return pd.DataFrame(filas)


def curva_recentrado(d: pd.DataFrame, fracciones=tuple(np.round(np.arange(0, 1.01, 0.1), 1)), n_splits: int = 5) -> pd.DataFrame:
    """Baja de |Y| fuera de muestra al sumar al preset una fracción de la mediana histórica (bitácora v2.6).

    Si la baja es máxima con una fracción menor que 1, restar la mediana completa se pasa: las medianas por
    producto × dimensión, calculadas con pocos rollos, están sobreajustadas."""
    from sklearn.model_selection import GroupKFold

    filas = []
    for k, (i_tr, i_te) in enumerate(GroupKFold(n_splits=n_splits).split(d, groups=d["programa_skp"])):
        tr, te = d.iloc[i_tr], d.iloc[i_te]
        med = tr.groupby(["producto", "dimension"])["y_corr"].median()
        m = pd.Series(med.reindex(pd.MultiIndex.from_frame(te[["producto", "dimension"]])).to_numpy(), index=te.index)
        m = m.fillna(tr["y_corr"].median())
        base = te["y_corr"].abs().mean()
        for f in fracciones:
            filas.append({"particion": k + 1, "fraccion": float(f), "baja_kN": base - (te["y_corr"] - f * m).abs().mean()})
    t = pd.DataFrame(filas)
    return t.groupby("fraccion")["baja_kN"].agg(baja_media="mean", baja_de="std").reset_index()


def calibrar_regla_paro(p_base: float, rollos_brazo_semana: int, semanas: int, umbral_pp: float = 1.0,
                        consecutivas: int = 2, multiplos=(1.0, 2.0, 3.0), replicas: int = 10_000,
                        semilla: int = 20251115) -> pd.DataFrame:
    """Probabilidad de que la regla de paro se active durante el experimento, por simulación (bitácora v2.6).

    Regla: la tasa semanal de defecto del brazo recentrado supera a la del otro en más de ``umbral_pp`` puntos
    porcentuales ``consecutivas`` semanas seguidas. ``multiplos`` es cuánto se multiplica la tasa del brazo
    recentrado (1 = sin diferencia real: falsa alarma)."""
    rng = np.random.default_rng(semilla)
    filas = []
    for mult in multiplos:
        a = rng.binomial(rollos_brazo_semana, p_base, size=(replicas, semanas)) / rollos_brazo_semana
        b = rng.binomial(rollos_brazo_semana, min(p_base * mult, 1.0), size=(replicas, semanas)) / rollos_brazo_semana
        supera = (b - a) * 100 > umbral_pp
        racha = np.zeros(replicas, dtype=int)
        activa = np.zeros(replicas, dtype=bool)
        primera = np.full(replicas, np.nan)
        for s in range(semanas):
            racha = np.where(supera[:, s], racha + 1, 0)
            nueva = (racha >= consecutivas) & ~activa
            primera[nueva] = s + 1
            activa |= nueva
        filas.append({"multiplo_de_la_tasa": mult, "tasa_brazo_recentrado_pct": 100 * min(p_base * mult, 1.0),
                      "prob_activar_pct": 100 * activa.mean(), "semana_mediana_de_activacion": float(np.nanmedian(primera)) if activa.any() else np.nan,
                      "rollos_brazo_semana": rollos_brazo_semana, "semanas": semanas, "replicas": replicas})
    return pd.DataFrame(filas)

