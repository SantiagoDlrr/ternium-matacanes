"""Pregunta integrada (plan, sección 8.G; bitácora v2.1).

¿Lo que se sabe del rollo al salir del MC4 (producto, dimensión, corona, cuña y temperatura) explica lo
que pasa en el Skinpass, tanto la corrección de bending como los defectos?

Une la Entrega I (criterios de "mala condición", declarados antes de tener datos del Skinpass) con los
registros del Skinpass. Es un análisis para explicar, no para predecir: usa la misma regresión con efectos
fijos de producto × dimensión × mes y errores agrupados por programa del artículo (``inferencia.fe_ols``)
y la misma descomposición con línea base por permutación (``inferencia.exceso_sobre_azar``).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import inferencia as inf
from .config import TABLAS_DIR

FE, CLUSTER = "celda", "programa_skp"
GRUPOS_DEFECTO = {
    "enrollado": {"TENSIÓN DE ENROLLADO", "MAL ENROLLADO"},
    "forma": {"ONDULACIÓN", "FUERA DE PLANEZA", "TABLEADO"},
    "superficie": {"MARCAS", "SOMBRAS", "MALTRATO", "RAYAS"},
}
NO_FISICOS = {"TENSIÓN DE ENROLLADO", "FALTA DE MUESTRA", "FALLA DE EQUIPO"}
RESULTADOS = {
    "y_corr": "Corrección de bending Y (kN)",
    "abs_y": "Magnitud de la corrección |Y| (kN)",
    "d_inspector": "Defecto de inspector en el Skinpass (pp)",
    "d_enrollado": "Defecto de enrollado en el Skinpass (pp)",
    "d_retenido": "RETENIDO en el Skinpass (pp; indicador)",
}
CRITERIOS = {
    "mala_condicion": "Mala condición (C1, C2 o C3)",
    "c1_cuna": "C1 · cuña > 1 % del espesor",
    "c2_corona": "C2 · corona relativa alta (p90 de su rango de espesor)",
    "c3_temp": "C3 · T. de enrollado fuera de tolerancia",
}
CONTINUAS = {
    "corona_rel_pct": "Corona relativa (pp del espesor)",
    "abs_cuna": "|Cuña relativa| (pp del espesor)",
    "dev_te": "T. enrollado real − objetivo (°C)",
    "dev_ta": "T. acabado real − objetivo (°C)",
}


# ----------------------------------------------------------------------------- datos
def defectos_por_tipo(s: pd.DataFrame) -> pd.DataFrame:
    """Defectos registrados por inspector con origen en el Skinpass: un renglón por (rollo MC4, defecto)."""
    fil = []
    for i in range(1, 6):
        fil.append(pd.DataFrame({
            "mat": s["Material Entrada"].astype("string"),
            "defecto": s[f"Defecto ({i})"].astype("string").str.strip().str.upper(),
            "auto": pd.to_numeric(s[f"Registro Automatico ({i})"], errors="coerce"),
            "obs": s[f"Observaciones ({i})"].astype("string").str.strip().str.upper(),
            "origen": s[f"Linea Origen ({i})"].astype("string")}))
    d = pd.concat(fil, ignore_index=True).dropna(subset=["defecto"])
    return d


def umbrales_entrega1() -> pd.Series:
    """Umbrales de corona de la Entrega I (p90 por rango de espesor), tal como se guardaron entonces."""
    u = pd.read_csv(TABLAS_DIR / "umbrales_corona.csv")
    return u.set_index("rango_espesor")["corona_rel_pct"]


def criterios(d: pd.DataFrame, corte_cuna: float = 1.0, umbral_corona: pd.Series | None = None) -> pd.DataFrame:
    """Criterios de la Entrega I (``src/condicion.py``) como 0/1, con cortes configurables para la robustez."""
    u = umbrales_entrega1() if umbral_corona is None else umbral_corona
    out = pd.DataFrame(index=d.index)
    cuna, cor = d["cuna_rel_pct"], d["corona_rel_pct"]
    out["c1_cuna"] = (cuna.abs() > corte_cuna).astype(float).mask(cuna.isna())
    out["c2_corona"] = (cor > d["rango_espesor"].astype(str).map(u).astype(float)).astype(float).mask(cor.isna())
    te, lo, hi = d["temp_enrollado_real_l"], d["Temp Enrollado Min"], d["Temp Enrollado Max"]
    out["c3_temp"] = ((te < lo) | (te > hi)).astype(float).mask(te.isna() | lo.isna())
    c = out[["c1_cuna", "c2_corona", "c3_temp"]]
    out["mala_condicion"] = c.eq(1).any(axis=1).astype(float).mask(c.isna().all(axis=1))
    return out


def preparar(a: pd.DataFrame, s: pd.DataFrame) -> pd.DataFrame:
    d = a.copy().reset_index(drop=True)
    dd = defectos_por_tipo(s)
    insp = dd[(dd["auto"] == 0) & (dd["origen"] == "SKP_PSQ")]
    ids = d["Material Salida"].astype("string")
    for g, nombres in GRUPOS_DEFECTO.items():
        d["d_" + g] = ids.isin(set(insp.loc[insp["defecto"].isin(nombres), "mat"])) * 100.0
    # post hoc (bitácora v2.1): defecto físico = de inspector, origen Skinpass, sin registros de comprobación
    d["d_fisico"] = ids.isin(set(insp.loc[~insp["defecto"].isin(NO_FISICOS), "mat"])) * 100.0
    d["d_tension"] = ids.isin(set(insp.loc[insp["defecto"].eq("TENSIÓN DE ENROLLADO"), "mat"])) * 100.0
    # exploratorio (tras la revisión independiente): resultado de la comprobación de enrollado
    ten = insp[insp["defecto"].eq("TENSIÓN DE ENROLLADO")]
    corre = ten["obs"].str.contains("SE CORRE", na=False) & ~ten["obs"].str.contains("NO SE CORRE", na=False)
    d["d_marca_corre"] = (ids.isin(set(ten.loc[corre, "mat"])) * 100.0).where(d["d_tension"] == 100)
    d["d_inspector"] = d["def_inspector_skp"] * 100.0
    d["d_retenido"] = d["retenido_skp"] * 100.0
    d["abs_y"] = d["y_corr"].abs()
    d["abs_cuna"] = d["cuna_rel_pct"].abs()
    d["inclusiones"] = d["def_inclus"].astype(float)
    d["retenido_mc4"] = d["Dictamen"].astype("string").eq("RETENIDO").astype(float)
    d["trae_defecto_mc4"] = ids.isin(set(dd.loc[dd["origen"].str.contains("MC4", na=False), "mat"])).astype(float)
    d = pd.concat([d, criterios(d)], axis=1)
    d["celda_sin_mes"] = d["producto"] + " | " + d["dimension"]
    d["mes_prog"] = d.groupby("programa_skp")["fecha_skp"].transform("min").dt.month
    hora = d["fecha_skp"].dt.hour
    d["bloque_8h"] = np.select([hora.between(7, 14), hora.between(15, 22)], ["07–15 h", "15–23 h"], "23–07 h")
    d["pos_prog_skp"] = d.sort_values("fecha_skp").groupby("programa_skp").cumcount() + 1
    return d


# ----------------------------------------------------------------------------- contrastes
def _fila(r: pd.Series, y: str, extra: dict) -> dict:
    return {"resultado": y, "exposicion": r["variable"], "efecto": r["coef"], "ic_inf": r["ic_inf"],
            "ic_sup": r["ic_sup"], "p": r["p"], "rollos": int(r["rollos"]), "programas": int(r["grupos_cluster"]), **extra}


def contrastes(d: pd.DataFrame, xs: list[str], juntas: bool, fe: str = FE, cluster: str = CLUSTER,
               resultados: list[str] | None = None, controles: list[str] | None = None,
               cluster2: str | None = None) -> pd.DataFrame:
    """Cada resultado contra cada exposición (por separado o juntas), con efectos fijos y errores agrupados."""
    filas, controles = [], controles or []
    for y in resultados or list(RESULTADOS):
        if juntas:
            r = inf.fe_ols(d, y, [*xs, *controles], fe, cluster, cluster2)
            filas += [_fila(q, y, {}) for _, q in r[r["variable"].isin(xs)].iterrows()]
        else:
            for x in xs:
                filas.append(_fila(inf.fe_ols(d, y, [x, *controles], fe, cluster, cluster2).iloc[0], y, {}))
    t = pd.DataFrame(filas)
    t = pd.concat([t, inf.bh(t["p"])], axis=1)
    return t


def robustez(d: pd.DataFrame, ref_umbral: pd.DataFrame) -> pd.DataFrame:
    """Las seis alternativas de la bitácora v2.1 para la familia principal."""
    xs = list(CRITERIOS)
    alternativas = {
        "(a) celda sin mes": dict(datos=d, fe="celda_sin_mes"),
        "(b) errores agrupados por día": dict(datos=d, cluster="dia_skp"),
        "(c) sin rollos divididos": dict(datos=d[~d["dividido"]]),
        "(e) ene–ago": dict(datos=d[d["mes_prog"] <= 8]),
        "(f) sep–dic": dict(datos=d[d["mes_prog"] >= 9]),
    }
    filas = []
    for nombre, k in alternativas.items():
        t = contrastes(k["datos"], xs, False, fe=k.get("fe", FE), cluster=k.get("cluster", CLUSTER))
        filas.append(t.assign(alternativa=nombre))
    # (d) cortes movidos: C1 a 0.5 % y 2 %; C2 a p80 y p95 (cuantiles en la población de la Entrega I)
    for nombre, corte, q in [("(d1) cortes laxos: cuña 0.5 %, corona p80", 0.5, 0.80),
                             ("(d2) cortes estrictos: cuña 2 %, corona p95", 2.0, 0.95)]:
        u = ref_umbral.groupby(ref_umbral["rango_espesor"].astype(str))["corona_rel_pct"].quantile(q)
        alt = d.drop(columns=xs).join(criterios(d, corte, u))
        filas.append(contrastes(alt, xs, False).assign(alternativa=nombre))
    return pd.concat(filas, ignore_index=True)


def veredicto(principal: pd.DataFrame, rob: pd.DataFrame) -> pd.DataFrame:
    """Regla fijada antes: q ≤ 0.05 y mismo signo con IC que excluye cero en ≥ 4 de 6 alternativas.

    Las dos variantes de cortes movidos cuentan como una sola alternativa (d): se exige que ambas cumplan."""
    r = rob.merge(principal[["resultado", "exposicion", "efecto"]], on=["resultado", "exposicion"], suffixes=("", "_base"))
    r["cumple"] = (np.sign(r["efecto"]) == np.sign(r["efecto_base"])) & ((r["ic_inf"] > 0) | (r["ic_sup"] < 0))
    r["grupo"] = r["alternativa"].str[:2]
    por_grupo = r.groupby(["resultado", "exposicion", "grupo"])["cumple"].all().reset_index()
    cuenta = por_grupo.groupby(["resultado", "exposicion"])["cumple"].sum().rename("alternativas_que_cumplen")
    out = principal.merge(cuenta, on=["resultado", "exposicion"])
    out["se_nota"] = (out["q_bh"] <= 0.05) & (out["alternativas_que_cumplen"] >= 4)
    return out


# ----------------------------------------------------------------------------- descomposición y descriptivos
def descomposiciones(d: pd.DataFrame, n_perm: int = 100, n_boot: int = 200) -> pd.DataFrame:
    filas = []
    for y in ["d_inspector", "d_enrollado", "abs_y"]:
        for grupo in ["programa_skp", "dia_skp"]:
            t = inf.exceso_sobre_azar(d, y, ["tipo", "producto", "dimension", grupo], grupo_boot="programa_skp",
                                      n_perm=n_perm, n_boot=n_boot)
            filas.append(t.assign(resultado=y, ultimo_nivel=grupo))
    return pd.concat(filas, ignore_index=True)


def tasa(d: pd.DataFrame, por: str, y: str = "d_inspector", min_rollos: int = 300) -> pd.DataFrame:
    """Tasa (%) por grupo con intervalo de Wilson al 95 % (descriptivo)."""
    g = d.groupby(por, observed=True)[y]
    n, k = g.size(), g.sum() / 100.0
    p = k / n
    z = 1.96
    centro = (p + z**2 / (2 * n)) / (1 + z**2 / n)
    half = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / (1 + z**2 / n)
    t = pd.DataFrame({"rollos": n, "tasa_pct": 100 * p, "ic_inf": 100 * (centro - half), "ic_sup": 100 * (centro + half)})
    return t[t["rollos"] >= min_rollos].sort_values("tasa_pct", ascending=False).reset_index()


def concentracion(d: pd.DataFrame, y: str = "d_inspector", por: str = "programa_skp") -> dict:
    """¿En cuántos programas se junta la mitad de los defectos?"""
    k = (d.groupby(por)[y].sum() / 100.0).sort_values(ascending=False)
    acum = k.cumsum() / k.sum()
    n50 = int((acum < 0.5).sum() + 1)
    return {"grupos": len(k), "grupos_con_la_mitad": n50, "pct_grupos_con_la_mitad": 100 * n50 / len(k),
            "pct_grupos_sin_defecto": 100 * float((k == 0).mean()),
            "pct_rollos_en_esos_grupos": 100 * d[por].isin(k.index[:n50]).mean()}


def persistencia(d: pd.DataFrame, y: str = "d_inspector") -> dict:
    """Tasa de defecto según si el rollo anterior del mismo programa tuvo defecto."""
    x = d.sort_values(["programa_skp", "fecha_skp"], kind="stable")
    prev = x.groupby("programa_skp")[y].shift(1)
    return {"tasa_si_previo_con_defecto": float(x.loc[prev == 100, y].mean()),
            "tasa_si_previo_sin_defecto": float(x.loc[prev == 0, y].mean()),
            "rollos_con_previo_con_defecto": int((prev == 100).sum())}


def extras_periodo_usuario(d: pd.DataFrame, s: pd.DataFrame) -> dict:
    """Descriptivo exploratorio (bitácora v2.1, ampliación): mes, usuario anonimizado y persistencia dentro de celda."""
    x = d.sort_values(["programa_skp", "fecha_skp"], kind="stable").copy()
    x["mes_skp_num"] = x["fecha_skp"].dt.month
    por_mes = x.groupby("mes_skp_num")["d_inspector"].mean().round(2).to_dict()
    u = (pd.DataFrame({"mat": s["Material Entrada"].astype("string"), "u": s["Usuario"].astype("string"),
                       "f": pd.to_datetime(s["Fecha Inicio"])}).sort_values("f").groupby("mat")["u"].first())
    x["usuario_skp"] = x["Material Salida"].astype("string").map(u)
    g = x.groupby("usuario_skp")["d_inspector"].agg(["mean", "size"])
    g = g[g["size"] >= 300]
    x["previo"] = x.groupby("programa_skp")["d_inspector"].shift(1) / 100.0
    r = inf.fe_ols(x, "d_inspector", ["previo"], FE, CLUSTER).iloc[0]
    x["previo_mismo_producto"] = x["previo"].where(x["producto"] == x.groupby("programa_skp")["producto"].shift(1))
    r2 = inf.fe_ols(x, "d_inspector", ["previo_mismo_producto"], FE, CLUSTER).iloc[0]
    # rachas: ¿cuántos defectos caen en tramos seguidos de 3 o más rollos con defecto dentro del programa?
    def_ = x["d_inspector"].eq(100)
    racha = (def_ != def_.groupby(x["programa_skp"]).shift(1)).cumsum()
    largo = def_.groupby([x["programa_skp"], racha]).transform("size").where(def_)
    return {"tasa_por_mes": por_mes,
            "usuarios_con_300_rollos": int(len(g)), "tasa_usuario_min": float(g["mean"].min()),
            "tasa_usuario_mediana": float(g["mean"].median()), "tasa_usuario_max": float(g["mean"].max()),
            "efecto_previo_con_defecto_pp": {"efecto": float(r["coef"]), "ic_inf": float(r["ic_inf"]), "ic_sup": float(r["ic_sup"])},
            "efecto_previo_mismo_producto_pp": {"efecto": float(r2["coef"]), "ic_inf": float(r2["ic_inf"]), "ic_sup": float(r2["ic_sup"])},
            "pct_defectos_en_rachas_de_3_o_mas": float(100 * (largo >= 3).sum() / def_.sum()),
            "pct_defectos_aislados": float(100 * (largo == 1).sum() / def_.sum())}


def post_hoc_fisico(d: pd.DataFrame, n_perm: int = 100, n_boot: int = 200) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Repite contrastes, descomposición y tasa mensual con el defecto físico de inspector (post hoc)."""
    c1 = contrastes(d, list(CRITERIOS), False, resultados=["d_fisico"]).assign(familia="criterios")
    c2 = contrastes(d, list(CONTINUAS), True, resultados=["d_fisico"]).assign(familia="continuas")
    dec = pd.concat([inf.exceso_sobre_azar(d, "d_fisico", ["tipo", "producto", "dimension", g], grupo_boot="programa_skp",
                                           n_perm=n_perm, n_boot=n_boot).assign(ultimo_nivel=g) for g in ["programa_skp", "dia_skp"]])
    mes = d.assign(mes=d["fecha_skp"].dt.month).groupby("mes")[["d_inspector", "d_tension", "d_fisico", "d_forma", "d_superficie"]].mean()
    return pd.concat([c1, c2], ignore_index=True), dec, mes


def solo_celdas_con_defecto(d: pd.DataFrame, ys: tuple[str, ...] = ("d_inspector", "d_fisico")) -> pd.DataFrame:
    """Contrastes de los criterios usando solo celdas con al menos un rollo con defecto (Beck, 2018)."""
    filas = []
    for y in ys:
        con = d.groupby(FE)[y].transform("max") > 0
        t = contrastes(d[con], list(CRITERIOS), False, resultados=[y])
        filas.append(t.assign(celdas_total=d[FE].nunique(), celdas_con_defecto=d.loc[con, FE].nunique(),
                              pct_rollos_en_celdas_con_defecto=100 * con.mean()))
    return pd.concat(filas, ignore_index=True)


def comprobacion_enrollado(d: pd.DataFrame) -> pd.DataFrame:
    """Entre los rollos con comprobación de enrollado: % en que la marca se corre, según cada criterio (exploratorio)."""
    t = d[d["d_tension"] == 100]
    filas = []
    for x in CRITERIOS:
        g = t.groupby(x)["d_marca_corre"].agg(["mean", "size"])
        r = inf.fe_ols(t, "d_marca_corre", [x], FE, CLUSTER).iloc[0]
        filas.append({"criterio": x, "pct_con_criterio": g["mean"].get(1.0, np.nan), "pct_sin_criterio": g["mean"].get(0.0, np.nan),
                      "rollos_con_criterio": int(g["size"].get(1.0, 0)), "rollos_sin_criterio": int(g["size"].get(0.0, 0)),
                      "efecto_dentro_de_celda_pp": r["coef"], "ic_inf": r["ic_inf"], "ic_sup": r["ic_sup"], "p": r["p"],
                      "rollos_en_la_regresion": int(r["rollos"])})
    return pd.DataFrame(filas)


def dentro_tanda_mc4(d: pd.DataFrame) -> pd.DataFrame:
    """Post hoc (bitácora v2.5): los contrastes principales y secundarios dentro de celda × tanda del MC4.

    Cierra el camino tanda del MC4 → planeza de entrada que el ajuste por producto, dimensión y mes deja abierto."""
    x = d.assign(celda_tanda_mc4=d[FE].astype(str) + " | " + d["Programa"].astype(str))
    c1 = contrastes(x, list(CRITERIOS), False, fe="celda_tanda_mc4").assign(familia="criterios")
    c2 = contrastes(x, list(CONTINUAS), True, fe="celda_tanda_mc4").assign(familia="continuas")
    return pd.concat([c1, c2], ignore_index=True)


def dos_agrupaciones(d: pd.DataFrame) -> pd.DataFrame:
    """Post hoc (bitácora v2.6): los contrastes con errores agrupados por las dos tandas a la vez (MC4 y Skinpass).

    Compara la lectura (¿el intervalo excluye el cero?) con la del agrupamiento principal, solo por tanda del Skinpass."""
    filas = []
    for xs, juntas, familia in [(list(CRITERIOS), False, "criterios"), (list(CONTINUAS), True, "continuas")]:
        base = contrastes(d, xs, juntas)
        dos = contrastes(d, xs, juntas, cluster2="Programa")
        m = dos.merge(base[["resultado", "exposicion", "ic_inf", "ic_sup"]], on=["resultado", "exposicion"], suffixes=("", "_una_via"))
        excl = lambda lo, hi: (lo > 0) | (hi < 0)
        m["cambia_lectura"] = excl(m["ic_inf"], m["ic_sup"]) != excl(m["ic_inf_una_via"], m["ic_sup_una_via"])
        m["ancho_relativo"] = (m["ic_sup"] - m["ic_inf"]) / (m["ic_sup_una_via"] - m["ic_inf_una_via"])
        filas.append(m.assign(familia=familia))
    return pd.concat(filas, ignore_index=True)


def periodo(d: pd.DataFrame) -> dict:
    """Cómo cambian los registros durante el año, por mes de proceso en el Skinpass (alimenta el artículo)."""
    mes = d["fecha_skp"].dt.month
    insp = d["d_inspector"]
    tardio = mes >= 10

    def fraccion(grupo: pd.Series) -> float:
        medias = insp.groupby(grupo).transform("mean")
        return float(((medias - insp.mean()) ** 2).sum() / ((insp - insp.mean()) ** 2).sum())

    g = d.assign(mes=mes).groupby("mes")
    por_mes = pd.DataFrame({
        "rollos": g.size(), "inspector": g["d_inspector"].mean(), "enrollado": g["d_enrollado"].mean(),
        "forma": g["d_forma"].mean(), "superficie": g["d_superficie"].mean(), "retenido": g["d_retenido"].mean(),
        "absY": g["abs_y"].mean(), "Y_mediana": g["y_corr"].median(), "mala_cond": 100 * g["mala_condicion"].mean()})
    return {
        "pct_defectos_inspector_en_oct_dic": float(100 * insp[tardio].sum() / insp.sum()),
        "pct_rollos_en_oct_dic": float(100 * tardio.mean()),
        "tasa_ene_sep": float(insp[~tardio].mean()), "tasa_oct_dic": float(insp[tardio].mean()),
        "fraccion_explicada_por_periodo": fraccion(tardio), "fraccion_explicada_por_mes": fraccion(mes),
        "por_mes": {str(int(k)): {c: (int(v) if c == "rollos" else round(float(v), 3)) for c, v in r.items()}
                    for k, r in por_mes.iterrows()},
    }

