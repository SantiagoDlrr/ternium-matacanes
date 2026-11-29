"""Cifras, figuras y tablas del artículo final con la pregunta adoptada (plan, bitácora v2.2 y v2.3).

No estima nada nuevo: arma el artículo con las tablas que guardaron los notebooks 07–13
(``outputs/tablas/``) y con unos cuantos conteos descriptivos de la tabla analítica.
Lo ejecuta ``notebooks/14_articulo_final.ipynb``.

Salidas:
- macros nuevas en ``outputs/tablas/cifras.json`` (→ ``articulo/generado/cifras.tex``);
- figuras en ``outputs/figuras/articulo/`` (``fig_n1`` a ``fig_n4``);
- tablas LaTeX ``tabla_soporte_niveles.tex``, ``tabla_prediccion.tex``, ``tabla_auditoria.tex``
  y ``tabla_llegada_secundarias.tex`` en ``outputs/tablas/``.
"""
from __future__ import annotations

import json

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .config import TABLAS_DIR
from .pregunta_integrada import defectos_por_tipo
from .resultados import fmt, guardar_cifras
from .visualizacion import ANCHO_DOBLE, ANCHO_SIMPLE

# Paleta validada (dos tonos distinguibles con daltonismo) y tintas de texto
AZUL, NARANJA, GRIS, TINTA, TINTA2 = "#257de0", "#f47230", "#9a9a9a", "#191919", "#555555"
MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]


def _leer(nombre: str) -> pd.DataFrame:
    return pd.read_csv(TABLAS_DIR / nombre)


def _json(nombre: str) -> dict:
    return json.loads((TABLAS_DIR / nombre).read_text(encoding="utf-8"))


def _descomp_skp() -> pd.DataFrame:
    """Descomposiciones de los resultados del Skinpass (la del defecto físico se guardó sin la columna ``resultado``)."""
    return pd.concat([_leer("integrada_descomposicion.csv"),
                      _leer("integrada_fisico_descomposicion.csv").assign(resultado="d_fisico")], ignore_index=True)


def _ic(lo: float, hi: float, nd: int = 1) -> str:
    return f"[{fmt(lo, nd)}, {fmt(hi, nd)}]"


# ============================================================================ conteos descriptivos
def conteos(d: pd.DataFrame, s: pd.DataFrame, defectos_mc4: pd.DataFrame) -> dict:
    """Conteos descriptivos que el texto cita y que no estaban guardados en una tabla (bitácora v2.3)."""
    c: dict = {}
    c["tandas_mc4"] = int(d["Programa"].nunique())
    c["mediana_rollos_tanda_mc4"] = float(d.groupby("Programa").size().median())
    c["mediana_tandas_skp_por_tanda_mc4"] = float(d.groupby("Programa")["programa_skp"].nunique().median())
    c["mediana_tandas_mc4_por_tanda_skp"] = float(d.groupby("programa_skp")["Programa"].nunique().median())
    con_corona = d["corona_rel_pct"].notna()
    c["tandas_mc4_con_corona"] = int(d.loc[con_corona, "Programa"].nunique())
    c["rollos_con_corona"] = int(con_corona.sum())
    # registros de «tensión de enrollado» en toda la tabla del Skinpass (un renglón por pieza y casilla de defecto)
    fil = []
    for i in range(1, 6):
        fil.append(pd.DataFrame({
            "defecto": s[f"Defecto ({i})"].astype("string").str.strip().str.upper(),
            "origen": s[f"Linea Origen ({i})"].astype("string"),
            "calidad": s[f"Calidad ({i})"].astype("string").str.strip().str.upper(),
            "fecha": pd.to_datetime(s["Fecha Inicio"], errors="coerce")}))
    t = pd.concat(fil, ignore_index=True)
    t = t[t["defecto"].eq("TENSIÓN DE ENROLLADO") & t["origen"].eq("SKP_PSQ")]
    c["reg_tension"] = int(len(t))
    c["reg_tension_primera_fecha"] = str(t["fecha"].min().date())
    c["reg_tension_sep"] = int((t["fecha"].dt.month == 9).sum())
    c["reg_tension_oct_dic"] = int((t["fecha"].dt.month >= 10).sum())
    c["reg_tension_aceptado"] = int(t["calidad"].eq("ACEPTADO").sum())
    # defecto de espesor del MC4 en la población analítica
    ids = set(d["Material Salida"].astype("string"))
    e = defectos_mc4[defectos_mc4["Material Salida"].astype("string").isin(ids)
                     & defectos_mc4["Defecto"].astype("string").str.strip().eq("ESPESOR (+/-)")]
    c["reg_espesor"] = int(len(e))
    c["pct_reg_espesor_automatico"] = float(100 * pd.to_numeric(e["Registro Automatico"], errors="coerce").eq(1).mean())
    ubic = e["Ubicacion"].astype("string").str.strip().str.upper()
    c["pct_reg_espesor_punta_cola"] = float(100 * ubic.isin(["INICIO", "FIN", "INICIO-FIN"]).mean())
    c["ubicaciones_espesor"] = ubic.value_counts().head(6).to_dict()
    esp, lo, hi = (pd.to_numeric(d[k], errors="coerce") for k in ("Espesor", "Espesor Mínimo", "Espesor Máximo"))
    c["rollos_espesor_fuera_tolerancia"] = int(((esp < lo) | (esp > hi)).sum())
    # soporte de los contrastes: rollos con cada criterio y celdas que tienen rollos con y sin él
    c["soporte_criterios"] = {}
    for k in ("c2_corona", "c1_cuna", "c3_temp"):
        x = d[d[k].notna()]
        g = x.groupby("celda")[k].agg(["min", "max", "size"])
        mixtas = g[(g["min"] == 0) & (g["max"] == 1)]
        c["soporte_criterios"][k] = {"rollos_con_criterio": int((x[k] == 1).sum()), "celdas_con_ambos": int(len(mixtas)),
                                     "rollos_en_esas_celdas": int(mixtas["size"].sum()),
                                     "rollos_con_criterio_en_esas_celdas": int(x.loc[x["celda"].isin(mixtas.index), k].sum())}
    c["pct_reg_espesor_todo"] = float(100 * ubic.eq("TODO").mean())
    # cuánto cambia el preset de bending con el tipo, el producto y la dimensión (fracción de su varianza, sin corregir por azar)
    pb = d["bend_preset"]
    sc_total = float(((pb - pb.mean()) ** 2).sum())
    for nombre, niveles in [("tipo", ["tipo"]), ("producto", ["tipo", "producto"]), ("producto_dimension", ["tipo", "producto", "dimension"])]:
        media = d.groupby(niveles)["bend_preset"].transform("mean")
        c[f"pct_var_preset_{nombre}"] = float(100 * (1 - ((pb - media) ** 2).sum() / sc_total))
    c["preset_valores_distintos"] = int(pb.nunique())
    # rollos por mes de proceso en el Skinpass (para la figura mensual)
    mes = d["fecha_skp"].dt.month
    g = d.assign(mes=mes).groupby("mes")
    por_mes = pd.DataFrame({"rollos": g.size(), "pct_registro_tension": g["d_tension"].mean(),
                            "pct_defecto_fisico": g["d_fisico"].mean(), "pct_defecto_inspector": g["d_inspector"].mean()})
    por_mes.round(3).to_csv(TABLAS_DIR / "articulo_registro_por_mes.csv")
    c["pct_rollos_registro_tension"] = float(d["d_tension"].mean())
    (TABLAS_DIR / "articulo_conteos.json").write_text(json.dumps(c, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    return c


# ============================================================================ macros para el texto
NIVEL = {"producto": "Producto", "dimension": "Dimension", "prog_mc4": "Tanda", "programa_skp": "Tanda", "dia_skp": "Dia"}
RES = {"y_corr": "Y", "abs_y": "AbsY", "d_inspector": "Insp", "d_enrollado": "Enr", "d_retenido": "Ret", "d_fisico": "Fis"}
EXPO = {"mala_condicion": "Mala", "c1_cuna": "Cuna", "c2_corona": "Corona", "c3_temp": "Temp", "inclusiones": "Incl",
        "corona_rel_pct": "Corona", "abs_cuna": "Cuna", "dev_te": "Te", "dev_ta": "Ta"}


def _macros_descomp(t: pd.DataFrame, prefijo: str, sufijo: str = "", con_ic: bool = True) -> dict:
    out = {}
    for _, r in t.iterrows():
        if r["nivel"] not in NIVEL:
            continue
        k = f"{prefijo}{NIVEL[r['nivel']]}{sufijo}"
        out[k] = fmt(100 * r["exceso"])
        if con_ic and pd.notna(r.get("exceso_ic_inf")):
            out[k + "IC"] = _ic(100 * r["exceso_ic_inf"], 100 * r["exceso_ic_sup"])
    return out


def cifras(c: dict) -> dict:
    """Todas las cifras nuevas que cita el texto, como cadenas ya formateadas."""
    m: dict = {}
    viejas = _json("cifras.json")
    n_skp = int(viejas["NRegistrosSKP"].replace(",", ""))
    sin_liga = int(viejas["NRegistrosSinLiga"].replace(",", ""))
    m["NRegistrosLigados"] = f"{n_skp - sin_liga:,}"
    m["PctRegistrosLigados"] = fmt(100 * (n_skp - sin_liga) / n_skp)
    m["NTandasMC"] = f"{c['tandas_mc4']:,}"
    m["NTandasMCCorona"] = f"{c['tandas_mc4_con_corona']:,}"
    m["NRollosCorona"] = f"{c['rollos_con_corona']:,}"
    m["MedianaRollosTandaMC"] = fmt(c["mediana_rollos_tanda_mc4"], 0)
    m["MedianaTandasSkpPorTandaMC"] = fmt(c["mediana_tandas_skp_por_tanda_mc4"], 0)
    m["MedianaTandasMCPorTandaSkp"] = fmt(c["mediana_tandas_mc4_por_tanda_skp"], 0)

    # --- descomposición de la condición de llegada (notebook 13)
    ll = _leer("h_descomposicion_llegada.csv")
    for res, pre in [("corona_rel_pct", "LlCorona"), ("abs_cuna", "LlCuna"), ("dev_te", "LlTemp"), ("mala_condicion_pct", "LlMala")]:
        g = ll[ll["resultado"].eq(res)]
        m.update(_macros_descomp(g[g["orden"].str.startswith("producto")], pre))
        m.update(_macros_descomp(g[g["orden"].str.startswith("dimensión")], pre, "Alt", con_ic=False))
    m.update(_macros_descomp(_leer("h_descomposicion_temperatura_sin_rfq8.csv"), "LlTempSin", con_ic=False))
    # --- descomposición de lo que pasa en el Skinpass (notebook 12)
    ds = _descomp_skp()
    for res, pre in [("abs_y", "DsAbsY"), ("d_inspector", "DsInsp"), ("d_fisico", "DsFis")]:
        g = ds[ds["resultado"].eq(res)]
        m.update(_macros_descomp(g[g["ultimo_nivel"].eq("programa_skp")], pre))
        m.update({k: v for k, v in _macros_descomp(g[g["ultimo_nivel"].eq("dia_skp")], pre).items() if "Dia" in k})

    # --- contrastes condición de llegada → Skinpass
    pr = _leer("integrada_principal.csv")
    cn = _leer("integrada_control_negativo.csv")
    fi = _leer("integrada_fisico_contrastes.csv")
    for t in (pr, cn, fi[fi["familia"].eq("criterios")]):
        for _, r in t.iterrows():
            k = f"Ct{RES[r['resultado']]}{EXPO[r['exposicion']]}"
            m[k] = fmt(r["efecto"], 2 if r["resultado"].startswith("d_") else 1)
            m[k + "IC"] = _ic(r["ic_inf"], r["ic_sup"], 2 if r["resultado"].startswith("d_") else 1)
            m[k + "Q"] = fmt(r["q_bh"], 2)
    alt = pr.set_index(["resultado", "exposicion"])["alternativas_que_cumplen"]
    m["NAltAbsYCorona"], m["NAltRetTemp"] = str(int(alt[("abs_y", "c2_corona")])), str(int(alt[("d_retenido", "c3_temp")]))
    m["NAltInspMax"] = str(int(alt.loc["d_inspector"].max()))
    for k, nom in [("c2_corona", "Corona"), ("c1_cuna", "Cuna"), ("c3_temp", "Temp")]:
        sc = c["soporte_criterios"][k]
        m[f"NSop{nom}Rollos"] = f"{sc['rollos_con_criterio']:,}"
        m[f"NSop{nom}Celdas"] = f"{sc['celdas_con_ambos']:,}"
        m[f"NSop{nom}RollosEnCeldas"] = f"{sc['rollos_con_criterio_en_esas_celdas']:,}"
    m["PctVarPresetTipo"], m["PctVarPresetProdDim"] = fmt(c["pct_var_preset_tipo"]), fmt(c["pct_var_preset_producto_dimension"], 0)
    m["NPresetValores"] = str(c["preset_valores_distintos"])
    m["NCtRollosTemp"] = f"{int(pr.loc[pr['exposicion'].eq('c3_temp'), 'rollos'].iloc[0]):,}"
    m["NCtPrincipales"] = str(len(pr))
    m["NCtPasan"] = str(int(pr["se_nota"].sum()))
    m["NCtICExcluyeCero"] = str(int(((pr["ic_inf"] > 0) | (pr["ic_sup"] < 0)).sum()))
    m["CtQMin"] = fmt(pr["q_bh"].min(), 2)
    m["NCtRollos"] = f"{int(pr['rollos'].max()):,}"
    m["NCtRollosForma"] = f"{int(pr['rollos'].min()):,}"
    m["NCtTandas"] = str(int(pr["programas"].max()))
    co = _leer("integrada_continuas.csv")
    for _, r in co.iterrows():
        k = f"Cc{RES[r['resultado']]}{EXPO[r['exposicion']]}"
        nd = 2 if r["resultado"].startswith("d_") else 1
        m[k], m[k + "IC"], m[k + "Q"] = fmt(r["efecto"], nd), _ic(r["ic_inf"], r["ic_sup"], nd), fmt(r["q_bh"], 2)
        m[k + "Abs"] = fmt(abs(r["efecto"]), nd)
    m["NCcContrastes"] = str(len(co))
    m["NCcPasan"] = str(int(co["rechaza_bh"].sum()))
    # comprobación post hoc (bitácora v2.5): los mismos contrastes dentro de la misma tanda del MC4
    tm = _leer("integrada_dentro_tanda_mc4.csv")
    m["NTmRollos"] = f"{int(tm['rollos'].max()):,}"
    m["NTmPasan"] = str(int(tm["rechaza_bh"].sum()))
    for _, r in tm.iterrows():
        if (r["resultado"], r["exposicion"]) in {("abs_y", "c2_corona"), ("d_inspector", "c2_corona"), ("d_inspector", "c1_cuna"),
                                                 ("d_inspector", "c3_temp"), ("y_corr", "corona_rel_pct")}:
            k = f"Tm{RES[r['resultado']]}{EXPO[r['exposicion']]}" + ("Cont" if r["familia"] == "continuas" else "")
            nd = 2 if r["resultado"].startswith("d_") else 1
            m[k], m[k + "IC"], m[k + "Abs"] = fmt(r["efecto"], nd), _ic(r["ic_inf"], r["ic_sup"], nd), fmt(abs(r["efecto"]), nd)
    # comprobaciones post hoc de la bitácora v2.6
    dv = _leer("integrada_dos_agrupaciones.csv")
    m["NDvContrastes"], m["NDvCambian"] = str(len(dv)), str(int(dv["cambia_lectura"].sum()))
    m["DvAnchoMin"], m["DvAnchoMax"] = fmt(dv["ancho_relativo"].min(), 2), fmt(dv["ancho_relativo"].max(), 2)
    paro = _leer("experimento_regla_paro.csv").set_index("multiplo_de_la_tasa")
    m["ExpParoFalsaAlarma"] = fmt(paro.loc[1.0, "prob_activar_pct"], 1)
    m["ExpParoDetectaDoble"], m["ExpParoDetectaTriple"] = fmt(paro.loc[2.0, "prob_activar_pct"], 0), fmt(paro.loc[3.0, "prob_activar_pct"], 0)
    m["ExpParoRollosBrazo"], m["ExpParoSemanas"] = f"{int(paro.loc[1.0, 'rollos_brazo_semana']):,}", str(int(paro.loc[1.0, "semanas"]))
    m["ExpParoTasaDoble"] = fmt(paro.loc[2.0, "tasa_brazo_recentrado_pct"], 1)
    ar = _leer("integrada_arrastre.csv")
    a = ar[ar["exposicion"].eq("c3_temp")].set_index("ajuste")
    m["RetTempAjDictamen"] = fmt(a.loc["+ dictamen del MC4", "efecto"])
    m["RetTempAjDefecto"] = fmt(a.loc["+ trae defecto con origen MC4", "efecto"])
    m["RetTempAjDefectoIC"] = _ic(a.loc["+ trae defecto con origen MC4", "ic_inf"], a.loc["+ trae defecto con origen MC4", "ic_sup"])
    rb = _leer("integrada_robustez.csv")
    sm = rb[rb["alternativa"].eq("(a) celda sin mes") & rb["resultado"].eq("d_inspector") & rb["exposicion"].eq("mala_condicion")].iloc[0]
    m["RobSinMesInspMala"], m["RobSinMesInspMalaIC"] = fmt(sm["efecto"]), _ic(sm["ic_inf"], sm["ic_sup"])
    m["NRobAlternativas"] = str(rb["alternativa"].nunique())
    ap = _json("integrada_apoyo.json")
    m["InspCrudoMala"] = fmt(ap["inspector_crudo_mala_condicion"])
    m["InspCrudoSinMala"] = fmt(ap["inspector_crudo_sin_mala_condicion"])
    m["MalaJunio"], m["MalaNoviembre"] = fmt(ap["mala_condicion_por_mes"]["6"], 0), fmt(ap["mala_condicion_por_mes"]["11"], 0)
    lg = _leer("h_logistica_vs_lineal.csv")
    m["NLogComparaciones"] = str(len(lg))
    m["NLogMismaLectura"] = str(int(lg["misma_lectura"].sum()))
    m["NLogCambiaSigno"] = str(int((np.sign(lg["dif_pp"]) != np.sign(lg["efecto"])).sum()))

    # --- tasas base
    b = pd.read_csv(TABLAS_DIR / "integrada_base.csv", index_col=0).iloc[:, 0]
    m["PctCuna"], m["PctCoronaAlta"], m["PctTempFuera"] = fmt(b["c1_cuna"]), fmt(b["c2_corona"]), fmt(b["c3_temp"])
    m["PctMalaCondicion"] = fmt(b["mala_condicion"])
    fb = _json("integrada_fisico_base.json")
    m["NFisico"], m["PctFisico"] = f"{fb['rollos_con_defecto_fisico']:,}", fmt(fb["pct"])
    m["NFisicoPorMes"] = fmt(fb["rollos_con_defecto_fisico"] / 12, 0)
    n_rollos = int(b["rollos"])
    m["NDefForma"], m["PctDefForma"] = str(int(round(b["d_forma"] * n_rollos / 100))), fmt(b["d_forma"])
    m["NRollosTension"] = f"{fb['rollos_con_registro_tension']:,}"
    m["PctRollosTension"] = fmt(c["pct_rollos_registro_tension"])
    mes = _leer("articulo_registro_por_mes.csv")
    m["PctFisicoMesMin"], m["PctFisicoMesMax"] = fmt(mes["pct_defecto_fisico"].min()), fmt(mes["pct_defecto_fisico"].max())
    m["PctTensionMesMax"] = fmt(mes["pct_registro_tension"].max())
    m["NRollosMesMin"], m["NRollosMesMax"] = f"{int(mes['rollos'].min()):,}", f"{int(mes['rollos'].max()):,}"
    ex = _json("integrada_extras.json")["arrastre"]
    m["NRetenidosSKP"] = f"{ex['retenidos_skp']:,}"
    m["PctRetYaRetMC"] = fmt(ex["pct_retenidos_ya_retenidos_en_mc4"], 0)
    m["PctRetDefectoMC"] = fmt(ex["pct_retenidos_con_defecto_origen_mc4"], 0)
    m["PctRetDefectoInspSKP"] = fmt(ex["pct_retenidos_con_defecto_inspector_skp"], 0)
    pe = _json("integrada_periodo.json")
    m["PctInspOctDic"], m["PctRollosOctDic"] = fmt(pe["pct_defectos_inspector_en_oct_dic"], 0), fmt(pe["pct_rollos_en_oct_dic"], 0)
    m["NRegTension"], m["NRegTensionSep"] = f"{c['reg_tension']:,}", str(c["reg_tension_sep"])
    m["NRegTensionOctDic"], m["NRegTensionAceptado"] = f"{c['reg_tension_oct_dic']:,}", f"{c['reg_tension_aceptado']:,}"
    m["NRollosMarcaCorre"], m["PctMarcaCorre"] = f"{ap['rollos_marca_se_corre']:,}", fmt(ap["pct_marca_se_corre"])

    # --- auditoría de etiquetas
    be = _json("h_base_etiquetas.json")
    m["PctAlgunDefectoMC"], m["PctRetenidoMC"] = fmt(be["pct_rollos_con_algun_defecto_mc4"]), fmt(be["pct_retenido_mc4"])
    m["PctDefEspesor"] = fmt(be["pct_def_espesor"])
    m["PctRegEspesorAuto"] = fmt(c["pct_reg_espesor_automatico"], 0)
    m["PctRegEspesorPuntaCola"] = fmt(c["pct_reg_espesor_punta_cola"], 0)
    m["NEspesorFueraTol"] = str(c["rollos_espesor_fuera_tolerancia"])
    m["PctRegEspesorTodo"] = fmt(c["pct_reg_espesor_todo"], 0)
    gl, gy = _leer("h_descomposicion_llegada.csv"), _leer("descomposicion_principal.csv")
    gl = gl[gl["resultado"].eq("corona_rel_pct") & gl["orden"].str.startswith("producto") & gl["nivel"].eq("prog_mc4")]
    m["NGruposTandaLlegada"] = f"{int(gl['grupos_en_el_nivel'].iloc[0]):,}"
    m["NGruposTandaY"] = f"{int(gy.loc[gy['nivel'].eq('programa_skp'), 'grupos_en_el_nivel'].iloc[0]):,}"
    au = casos_auditoria()
    m["NAuCasos"], m["NAuReglas"] = str(len(au)), str(int(au["es_regla"].sum()))
    m["NAuEtiquetas"] = str(au["etiqueta"].nunique())
    m["NAuReglasRegistradas"] = str(int((au["es_regla"] & ~au["post_hoc"]).sum()))
    m["NAuPostHoc"] = str(int(au["post_hoc"].sum()))
    for _, r in au.iterrows():
        k = "Au" + CLAVE_AU[r["caso"]]
        m[k + "P"], m[k + "E"] = fmt(r["precision"], 2), fmt(r["exhaustividad"], 2)
    dt = _json("h_desviacion_temperatura.json")
    m["NProdTempDesfasada"] = str(dt["productos_con_mediana_abs_mayor_10"])

    # --- complemento predictivo (notebook 11)
    p = tabla_prediccion_datos()
    for _, r in p.iterrows():
        k = "Pv" + CLAVE_PV[r["modelo"]]
        m[k + "Agr"], m[k + "AgrDE"], m[k + "Temp"] = fmt(r["agr_media"]), fmt(r["agr_de"]), fmt(r["temporal"])
    q = p.set_index("modelo")
    m["PvGananciaMCAgr"] = fmt(q.loc["base (norma, grado, dimensión)", "agr_media"] - q.loc["+ corona y temperaturas (MC4)", "agr_media"])
    m["PvGananciaMCTemp"] = fmt(q.loc["base (norma, grado, dimensión)", "temporal"] - q.loc["+ corona y temperaturas (MC4)", "temporal"])
    m["PvMCvsProductoAgr"] = fmt(q.loc["+ corona y temperaturas (MC4)", "agr_media"] - q.loc["ref_producto", "agr_media"])
    m["PvMCvsProductoTemp"] = fmt(q.loc["+ corona y temperaturas (MC4)", "temporal"] - q.loc["ref_producto", "temporal"])
    m["PvPerdidaMCTemp"] = fmt(q.loc["+ corona y temperaturas (MC4)", "temporal"] - q.loc["base (norma, grado, dimensión)", "temporal"])
    pp = _leer("prediccion_v2_principal.csv").groupby("esquema")["MAE_modelo"].mean()
    m["PvPrincipalAgr"], m["PvPrincipalTemp"] = fmt(pp["agrupada"]), fmt(pp["temporal"])
    tr = _leer("prediccion_v2_traduccion.csv").mean(numeric_only=True)  # referencias con mediana (solo por tanda)
    m["PvMedianaGlobalAgr"], m["PvMedianaProductoAgr"] = fmt(tr["recentrar_mediana_global"]), fmt(tr["recentrar_mediana_producto"])
    cons = t_bloques().loc["+ consignas del Skinpass"]
    m["PvConsignasAgr"], m["PvConsignasTemp"] = fmt(cons["agr_media"]), fmt(cons["temporal"])
    ve = _json("prediccion_v2_veredicto.json")  # criterio fijado antes (contra la media de producto × dimensión)
    m["PvCriterioAgr"], m["PvCriterioTemp"] = fmt(ve["mejora_MAE_agrupada_kN"]), fmt(ve["mejora_MAE_temporal_kN"])
    m["PvCriterioParticiones"] = str(ve["particiones_que_mejoran"])
    m["PvPrincipalVsProductoAgr"] = fmt(ve["mejora_vs_ref_producto_agrupada_kN"])
    m["PvPrincipalVsProductoTemp"] = fmt(abs(ve["mejora_vs_ref_producto_temporal_kN"]))
    return m


# ============================================================================ auditoría: casos
CLAVE_AU = {"dictamen_mc4": "DictA", "dictamen_mc4_b": "DictB", "retenido_skp": "RetA", "retenido_skp_b": "RetB",
            "def_peso_mas": "PesoMas", "def_peso_menos": "PesoMenos", "def_espesor": "Espesor", "def_ancho": "Ancho",
            "def_te_pm": "TEnr", "def_ta_pm": "TAcab", "registro_tension": "Tension"}
NOMBRE_AU = {
    "dictamen_mc4_b": ("Dictamen RETENIDO del MC4", "n.º de sus defectos con dictamen RETENIDO"),
    "retenido_skp_b": ("RETENIDO en el Skinpass", "n.º de sus defectos con calidad RETENIDO"),
    "def_peso_mas": ("Defecto PESO (+) del MC4", "peso del rollo contra su máximo"),
    "def_peso_menos": ("Defecto PESO (−) del MC4", "peso del rollo contra su mínimo"),
    "def_espesor": ("Defecto ESPESOR (+/−) del MC4", "espesor del rollo contra mínimo y máximo"),
    "dictamen_mc4": ("Dictamen RETENIDO del MC4", "n.º de defectos del rollo"),
    "def_ta_pm": ("Defecto T. DE ACABADO (+/−) del MC4", "temperatura contra mínimo y máximo"),
    "def_ancho": ("Defecto ANCHO (+/−) del MC4", "ancho del rollo contra mínimo y máximo"),
    "retenido_skp": ("RETENIDO en el Skinpass", "retenido en el MC4, defecto del MC4, n.º de defectos"),
    "def_te_pm": ("Defecto T. DE ENROLLADO (+/−) del MC4", "temperatura contra mínimo y máximo"),
    "registro_tension": ("Registro TENSIÓN DE ENROLLADO (Skinpass)", "día del año y espesor objetivo"),
}


def casos_auditoria() -> pd.DataFrame:
    a = _leer("h_auditoria_arboles.csv").assign(post_hoc=False)
    b = _leer("h_auditoria_arboles_post_hoc.csv").assign(post_hoc=True)
    t = pd.concat([a, b], ignore_index=True)
    t["minimo"] = t[["precision", "exhaustividad"]].min(axis=1)
    orden = list(NOMBRE_AU)
    t["orden"] = t["caso"].map({k: i for i, k in enumerate(orden)})
    return t.sort_values("orden").reset_index(drop=True)


# ============================================================================ figuras
def _estilo_eje(ax, grid_x: bool = True):
    ax.tick_params(length=0, colors=TINTA2)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color("#c8c8c8")
        ax.spines[sp].set_linewidth(0.6)
    if grid_x:
        ax.grid(axis="x", color="#e6e6e6", lw=0.5)
        ax.set_axisbelow(True)


def fig_descomposicion(c: dict):
    """Producto, dimensión y tanda: cuánto pesa cada uno en la corona de llegada y en la corrección de bending."""
    ll = _leer("h_descomposicion_llegada.csv")
    a = ll[ll["resultado"].eq("corona_rel_pct") & ll["orden"].str.startswith("producto")].set_index("nivel")
    b = _leer("descomposicion_principal.csv").set_index("nivel")
    paneles = [
        ("(a) Corona relativa con que llega el rollo", a, ["producto", "dimension", "prog_mc4"],
         ["Producto", "Dimensión", "Tanda del MC4"],
         f"n = {int(a['rollos'].iloc[0]):,} rollos, {c['tandas_mc4_con_corona']:,} tandas del MC4"),
        ("(b) Corrección de bending", b, ["producto", "dimension", "programa_skp"],
         ["Producto", "Dimensión", "Tanda del Skinpass"],
         f"n = {int(b['rollos'].iloc[0]):,} rollos, {int(_json('cifras.json')['NProgramas'])} tandas del Skinpass"),
    ]
    fig, axs = plt.subplots(1, 2, figsize=(ANCHO_DOBLE, 1.95), layout="none")
    fig.subplots_adjust(left=0.135, right=0.99, top=0.80, bottom=0.21, wspace=0.50)
    for ax, (titulo, t, niveles, nombres, n) in zip(axs, paneles):
        y = np.arange(len(niveles))[::-1]
        v = 100 * t.loc[niveles, "exceso"].to_numpy()
        lo, hi = 100 * t.loc[niveles, "exceso_ic_inf"].to_numpy(), 100 * t.loc[niveles, "exceso_ic_sup"].to_numpy()
        ax.barh(y, v, height=0.52, color=AZUL, lw=0)
        ax.errorbar(v, y, xerr=[v - lo, hi - v], fmt="none", ecolor=TINTA, elinewidth=0.9, capsize=2.5)
        for yi, vi, li, hi_ in zip(y, v, lo, hi):
            ax.text(hi_ + 0.8, yi, f"{vi:.1f}  [{li:.1f}, {hi_:.1f}]", va="center", fontsize=7.6, color=TINTA)
        ax.set_yticks(y, nombres, fontsize=8, color=TINTA)
        ax.set_ylim(-0.6, len(niveles) - 0.4)
        ax.set_xlim(0, 47)
        ax.set_xticks([0, 10, 20, 30])
        ax.set_xlabel("Puntos de la variación por encima del azar", fontsize=7.6, color=TINTA2)
        ax.set_title(f"{titulo}\n", loc="left", fontsize=8.5, color=TINTA, pad=1)
        ax.text(0, 1.03, n, transform=ax.transAxes, fontsize=7.4, color=TINTA2, va="bottom")
        _estilo_eje(ax)
        ax.tick_params(axis="y", labelcolor=TINTA)
    return fig


def fig_contrastes():
    """Criterios de llegada → tres resultados del Skinpass, dentro de producto × dimensión × mes, con el control negativo."""
    pr, cn = _leer("integrada_principal.csv"), _leer("integrada_control_negativo.csv")
    b = pd.read_csv(TABLAS_DIR / "integrada_base.csv", index_col=0).iloc[:, 0]
    incl = float(_json("cifras.json")["PctInclusiones"])
    filas = [("c2_corona", f"Corona alta\n({b['c2_corona']:.1f} % de los rollos)", AZUL),
             ("c1_cuna", f"Cuña mayor a 1 %\n({b['c1_cuna']:.1f} %)", AZUL),
             ("c3_temp", f"T. de enrollado fuera\nde tolerancia ({b['c3_temp']:.1f} %)", AZUL),
             ("inclusiones", f"Inclusiones del acero\n(control negativo; {incl:.1f} %)", GRIS)]
    paneles = [("abs_y", "(a) Magnitud de la\ncorrección de bending", "kN", 1),
               ("d_inspector", "(b) Rollos con defecto\nde inspector", "puntos porcentuales", 2),
               ("d_retenido", "(c) Rollos retenidos\nen el Skinpass", "puntos porcentuales", 2)]
    t = pd.concat([pr, cn], ignore_index=True)
    fig, axs = plt.subplots(1, 3, figsize=(ANCHO_DOBLE, 2.45), layout="none", sharey=True)
    fig.subplots_adjust(left=0.215, right=0.985, top=0.80, bottom=0.185, wspace=0.12)
    y = np.arange(len(filas))[::-1]
    for ax, (res, titulo, unidad, nd) in zip(axs, paneles):
        ax.axvline(0, color=TINTA, lw=0.7, zorder=1)
        g = t[t["resultado"].eq(res)].set_index("exposicion")
        for yi, (ex, _, col) in zip(y, filas):
            r = g.loc[ex]
            ax.plot([r["ic_inf"], r["ic_sup"]], [yi, yi], color=col, lw=1.6, solid_capstyle="round", zorder=2)
            ax.plot(r["efecto"], yi, "o", color=col, ms=5.5, mec="white", mew=0.8, zorder=3)
            ax.text(r["efecto"], yi + 0.3, f"{r['efecto']:+.{nd}f}".replace("-", "−"), ha="center", va="center",
                    fontsize=7.3, color=TINTA, zorder=4,
                    bbox=dict(boxstyle="square,pad=0.12", fc="white", ec="none"))
        lim = 1.12 * np.abs(g.loc[[f[0] for f in filas], ["ic_inf", "ic_sup"]].to_numpy()).max()
        ax.set_xlim(-lim, lim)
        ax.set_ylim(-0.55, len(filas) - 0.3)
        ax.set_title(titulo, loc="left", fontsize=8.3, color=TINTA, pad=4)
        ax.set_xlabel(f"Diferencia ({unidad})", fontsize=7.6, color=TINTA2)
        _estilo_eje(ax)
    axs[0].set_yticks(y, [f[1] for f in filas], fontsize=7.6)
    axs[0].tick_params(axis="y", labelcolor=TINTA)
    return fig


def fig_auditoria():
    """Precisión y exhaustividad con que un árbol de una o dos preguntas reconstruye cada etiqueta."""
    from matplotlib.lines import Line2D

    t = casos_auditoria()
    fig, ax = plt.subplots(figsize=(ANCHO_DOBLE, 3.4), layout="none")
    fig.subplots_adjust(left=0.47, right=0.885, top=0.875, bottom=0.125)
    y = np.arange(len(t))[::-1]
    ax.axvspan(0.95, 1.02, color="#eaf2fc", lw=0, zorder=0)
    ax.axvline(0.95, color=TINTA2, lw=0.7, ls=(0, (3, 2)), zorder=1)
    for yi, r in zip(y, t.itertuples()):
        ax.plot([r.precision, r.exhaustividad], [yi, yi], color="#c4c4c4", lw=1.4, zorder=2)
        ax.plot(r.precision, yi, "o", color=AZUL, ms=7.5, mec="white", mew=0.8, zorder=3)
        ax.plot(r.exhaustividad, yi, "D", color=NARANJA, ms=4.2, mec="white", mew=0.7, zorder=4)
        ax.text(1.045, yi, f"{r.pct_con_etiqueta:.1f} %", va="center", ha="left", fontsize=7.4, color=TINTA,
                transform=ax.get_yaxis_transform())
        nombre, cols = NOMBRE_AU[r.caso]
        ax.text(-0.03, yi + 0.17, nombre + (" *" if r.post_hoc else ""), va="center", ha="right", fontsize=7.7,
                color=TINTA, weight="bold" if r.es_regla else "normal", transform=ax.get_yaxis_transform())
        ax.text(-0.03, yi - 0.2, "con: " + cols, va="center", ha="right", fontsize=7.0, color=TINTA2,
                transform=ax.get_yaxis_transform())
    n_reglas = int(t["es_regla"].sum())
    ax.axhline(len(t) - n_reglas - 0.5, color="#c8c8c8", lw=0.6)
    ax.text(1.045, len(t) - 0.42, "% de rollos\ncon ella", va="bottom", ha="left", fontsize=7.2, color=TINTA2,
            transform=ax.get_yaxis_transform(), linespacing=1.05)
    ax.text(0.93, len(t) - 1.0, "Franja azul: la etiqueta es una regla\n(precisión y exhaustividad ≥ 0.95)", va="center", ha="right",
            fontsize=7.2, color=TINTA2, linespacing=1.15)
    ax.set_yticks([])
    ax.set_ylim(-0.6, len(t) - 0.45)
    ax.set_xlim(0, 1.02)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 0.95])
    ax.set_xticklabels(["0", "0.25", "0.50", "0.75", "0.95"])
    ax.set_xlabel("Valor fuera de muestra (5 particiones agrupadas por tanda)", fontsize=7.6, color=TINTA2)
    _estilo_eje(ax)
    ax.spines["left"].set_visible(False)
    h = [Line2D([], [], color=AZUL, marker="o", ls="", ms=7, mec="white", label="Precisión: de los que el árbol marca, cuántos tienen la etiqueta"),
         Line2D([], [], color=NARANJA, marker="D", ls="", ms=4.5, mec="white", label="Exhaustividad: de los que tienen la etiqueta, cuántos encuentra")]
    fig.legend(handles=h, loc="upper left", bbox_to_anchor=(0.005, 1.0), fontsize=7.4, handletextpad=0.3, frameon=False,
               ncol=1, labelcolor=TINTA)
    return fig


def fig_registro_mensual(c: dict):
    """Por mes de proceso en el Skinpass: rollos con registro de «tensión de enrollado» y con defecto físico."""
    t = _leer("articulo_registro_por_mes.csv")
    fig, ax = plt.subplots(figsize=(ANCHO_SIMPLE, 2.35), layout="none")
    fig.subplots_adjust(left=0.125, right=0.975, top=0.88, bottom=0.12)
    x = t["mes"].to_numpy()
    ax.plot(x, t["pct_registro_tension"], color=AZUL, lw=2, marker="o", ms=3.5, mec="white", mew=0.6, zorder=3)
    ax.plot(x, t["pct_defecto_fisico"], color=NARANJA, lw=2, marker="o", ms=3.5, mec="white", mew=0.6, zorder=3)
    ax.annotate("Primer registro:\n19 de septiembre", xy=(8.95, float(t.loc[t["mes"].eq(9), "pct_registro_tension"].iloc[0]) + 0.3),
                xytext=(6.6, 8.2), ha="center", va="center", fontsize=7.3, color=TINTA2, linespacing=1.1,
                arrowprops=dict(arrowstyle="-", color=TINTA2, lw=0.6, shrinkA=2, shrinkB=2))
    ymax = float(t["pct_registro_tension"].max())
    ax.text(9.25, 0.66 * ymax, "Registro de\n«tensión de\nenrollado»", ha="right", va="center", fontsize=7.6, color=TINTA,
            linespacing=1.1)
    ax.text(4.5, float(t["pct_defecto_fisico"].max()) + 0.9, "Defecto físico (inspector)", ha="center",
            va="bottom", fontsize=7.6, color=TINTA)
    ax.set_xticks(x, [MESES[i - 1] for i in x], fontsize=7.4)
    ax.set_ylim(0, ymax * 1.1)
    ax.set_xlim(0.6, 12.4)
    ax.set_ylabel("% de los rollos del mes", fontsize=7.6, color=TINTA2)
    ax.set_title(f"n = {int(t['rollos'].sum()):,} rollos; entre {int(t['rollos'].min()):,} y {int(t['rollos'].max()):,} por mes",
                 loc="left", fontsize=7.4, color=TINTA2, weight="normal", pad=3)
    _estilo_eje(ax, grid_x=False)
    ax.grid(axis="y", color="#e6e6e6", lw=0.5)
    return fig


# ============================================================================ tablas LaTeX
def _escribe(nombre: str, lineas: list[str]) -> None:
    (TABLAS_DIR / nombre).write_text("\n".join(lineas) + "\n", encoding="utf-8")


def tabla_soporte(c: dict) -> None:
    """Soporte: grupos por nivel y frecuencia de cada condición, resultado y etiqueta."""
    v = _json("cifras.json")
    b = pd.read_csv(TABLAS_DIR / "integrada_base.csv", index_col=0).iloc[:, 0]
    be, fb = _json("h_base_etiquetas.json"), _json("integrada_fisico_base.json")
    niveles = [("Producto (norma y grado)", v["NProductos"], f"{v['NProdGrandes']} con 300 rollos o más ({v['PctRollosProdGrandes']}\\,\\% de los rollos)"),
               ("Dimensión (rango de espesor $\\times$ ancho)", v["NDimensiones"], "valores pedidos, no medidos"),
               ("Tanda del MC4", f"{c['tandas_mc4']:,}", f"mediana de {c['mediana_rollos_tanda_mc4']:.0f} rollos de esta población"),
               ("Tanda del Skinpass", v["NProgramas"], f"mediana de {v['MedianaRollosPrograma']} rollos"),
               ("Celda (producto $\\times$ dimensión $\\times$ mes)", v["NCeldas"], "")]
    sop = _leer("soporte_resumen.csv")
    pct5 = float(sop.loc[sop["Tipo"].eq("Total"), "% rollos en celdas ≥5"].iloc[0])
    niveles[-1] = (niveles[-1][0], niveles[-1][1], f"{pct5:.1f}\\,\\% de los rollos en celdas de 5 o más")
    tasas = [("Corona alta para su espesor", b["c2_corona"]), ("Cuña mayor a 1\\,\\% del espesor", b["c1_cuna"]),
             ("T. de enrollado fuera de tolerancia", b["c3_temp"]),
             ("Algún defecto registrado en el MC4", be["pct_rollos_con_algun_defecto_mc4"]),
             ("Defecto ESPESOR (+/$-$) del MC4", be["pct_def_espesor"]),
             ("Dictamen RETENIDO en el MC4", be["pct_retenido_mc4"]),
             ("RETENIDO en el Skinpass", b["d_retenido"]),
             ("Defecto de inspector en el Skinpass", b["d_inspector"]),
             ("\\quad registro de ``tensión de enrollado''", c["pct_rollos_registro_tension"]),
             ("\\quad defecto físico (\\emph{post hoc})", fb["pct"])]
    lin = [r"\begin{tabular}{L{4.2cm}rL{4.3cm}@{\hspace{0.6cm}}L{4.8cm}r}", r"\toprule",
           r"Nivel & Grupos & Nota & Condición, etiqueta o resultado & \% de rollos \\", r"\midrule"]
    for i in range(max(len(niveles), len(tasas))):
        izq = " & ".join(niveles[i]) if i < len(niveles) else " & & "
        der = f"{tasas[i][0]} & {tasas[i][1]:.1f}" if i < len(tasas) else " & "
        lin.append(f"{izq} & {der} \\\\")
    lin += [r"\bottomrule", r"\end{tabular}"]
    _escribe("tabla_soporte_niveles.tex", lin)


CLAVE_PV = {"ref_global": "RefGlobal", "ref_producto": "RefProducto", "ref_producto_dimension": "RefProdDim",
            "base (norma, grado, dimensión)": "Base", "+ corona y temperaturas (MC4)": "MC", "completo": "Completo"}
NOMBRE_PV = {"ref_global": "Referencia: media global", "ref_producto": "Referencia: media del producto",
             "ref_producto_dimension": "Referencia: media de producto $\\times$ dimensión",
             "base (norma, grado, dimensión)": "Modelo: producto y dimensión",
             "+ corona y temperaturas (MC4)": "Modelo: + corona y temperaturas del MC4",
             "completo": "Modelo: + rodillos y consignas del Skinpass"}


def t_bloques() -> pd.DataFrame:
    """Error absoluto medio de cada modelo y referencia del notebook 11: media y DE por tanda, y valor por fechas."""
    t = _leer("prediccion_v2_bloques.csv")
    agr = t[t["esquema"].eq("agrupada")].groupby("modelo")["MAE"].agg(agr_media="mean", agr_de="std")
    tem = t[t["esquema"].eq("temporal")].set_index("modelo")["MAE"].rename("temporal")
    return agr.join(tem)


def tabla_prediccion_datos() -> pd.DataFrame:
    return t_bloques().loc[list(CLAVE_PV)].reset_index()


def tabla_prediccion() -> None:
    p = tabla_prediccion_datos()
    lin = [r"\begin{tabular}{L{4.55cm}rr}", r"\toprule",
           r" & \multicolumn{2}{c}{Error absoluto medio (kN)} \\", r"\cmidrule(l){2-3}",
           r" & Por tanda & Por fechas \\", r"\midrule"]
    for _, r in p.iterrows():
        if r["modelo"] == "base (norma, grado, dimensión)":
            lin.append(r"\addlinespace")
        lin.append(f"{NOMBRE_PV[r['modelo']]} & {r['agr_media']:.1f} ({r['agr_de']:.1f}) & {r['temporal']:.1f} \\\\")
    lin += [r"\bottomrule", r"\end{tabular}"]
    _escribe("tabla_prediccion.tex", lin)


def tabla_llegada_secundarias() -> None:
    """Anexo: descomposición de las medidas secundarias de llegada y de los resultados secundarios del Skinpass."""
    ll = _leer("h_descomposicion_llegada.csv")
    ll = ll[ll["orden"].str.startswith("producto")]
    ds = _descomp_skp()
    ds = ds[ds["ultimo_nivel"].eq("programa_skp")]
    filas = [("Corona relativa al llegar", ll, "corona_rel_pct", "prog_mc4"), ("Cuña relativa al llegar (valor absoluto)", ll, "abs_cuna", "prog_mc4"),
             ("Desviación de la T. de enrollado", ll, "dev_te", "prog_mc4"),
             ("«Mala condición» de la Entrega I", ll, "mala_condicion_pct", "prog_mc4"),
             ("Magnitud de la corrección de bending", ds, "abs_y", "programa_skp"),
             ("Defecto de inspector en el Skinpass", ds, "d_inspector", "programa_skp"),
             ("Defecto físico en el Skinpass (post hoc)", ds, "d_fisico", "programa_skp")]
    lin = [r"\begin{tabular}{L{5.6cm}rrrr}", r"\toprule",
           r"Medida & Rollos & Producto & Dimensión & Tanda \\", r"\midrule"]
    for nombre, t, res, tanda in filas:
        g = t[t["resultado"].eq(res)].set_index("nivel")
        cel = [f"{100 * g.loc[n, 'exceso']:.1f} [{100 * g.loc[n, 'exceso_ic_inf']:.1f}, {100 * g.loc[n, 'exceso_ic_sup']:.1f}]"
               for n in ("producto", "dimension", tanda)]
        if res == "abs_y":
            lin.append(r"\addlinespace")
        lin.append(f"{nombre} & {int(g['rollos'].iloc[0]):,} & " + " & ".join(cel).replace("-", "$-$") + r" \\")
    lin += [r"\bottomrule", r"\end{tabular}"]
    _escribe("tabla_llegada_secundarias.tex", lin)


def tabla_auditoria() -> None:
    """Anexo: los once casos de la auditoría con todas sus métricas."""
    t = casos_auditoria()
    lin = [r"\begin{tabular}{L{4.2cm}L{4.4cm}rrrrrl}", r"\toprule",
           r"Etiqueta & Columnas que usa el árbol & \% rollos & Prec. & Exh. & F1 & Exact. (may.) & Regla \\", r"\midrule"]
    for r in t.itertuples():
        nombre, cols = NOMBRE_AU[r.caso]
        lin.append(f"{nombre}{'$^{*}$' if r.post_hoc else ''} & {cols} & {r.pct_con_etiqueta:.1f} & {r.precision:.2f} & "
                   f"{r.exhaustividad:.2f} & {r.F1:.2f} & {r.exactitud:.2f} ({r.exactitud_clase_mayoritaria:.2f}) & "
                   f"{'Sí' if r.es_regla else 'No'} \\\\".replace("−", "$-$").replace("%", r"\%"))
    lin += [r"\bottomrule", r"\end{tabular}"]
    _escribe("tabla_auditoria.tex", lin)


# ============================================================================ todo junto
def generar(d: pd.DataFrame, s: pd.DataFrame, defectos_mc4: pd.DataFrame) -> dict:
    from .visualizacion import estilo_articulo, guardar_articulo

    c = conteos(d, s, defectos_mc4)
    m = cifras(c)
    guardar_cifras(m)
    estilo_articulo()
    for nombre, fig in [("fig_n1_descomposicion", fig_descomposicion(c)), ("fig_n2_contrastes", fig_contrastes()),
                        ("fig_n3_auditoria", fig_auditoria()), ("fig_n4_registro_mensual", fig_registro_mensual(c))]:
        guardar_articulo(fig, nombre)
        plt.close(fig)
    tabla_soporte(c)
    tabla_prediccion()
    tabla_llegada_secundarias()
    tabla_auditoria()
    return m
