"""Tabla completa de contrastes examinados (plan, sección 11) → ``outputs/tablas/contrastes_completos.csv``.

Reúne, desde las salidas de los notebooks 08–13, todo lo que se estimó (no solo lo que aparece
en el cuerpo del artículo), con estimación, intervalo, unidades, valor p y valor q de
Benjamini–Hochberg donde corresponde. ``consolidar()`` reúne lo de los notebooks 08–10;
``consolidar(ampliada=True)`` agrega lo de los notebooks 11–13 (lo llama el notebook 14).
"""
from __future__ import annotations

import pandas as pd

from .config import TABLAS_DIR

COLS = ["familia", "contraste", "resultado", "estimacion", "ic_inf", "ic_sup", "unidades", "p", "q_bh",
        "rollos", "grupos", "nota"]


def _leer(nombre: str) -> pd.DataFrame:
    return pd.read_csv(TABLAS_DIR / nombre)


def consolidar(ampliada: bool = False) -> pd.DataFrame:
    filas = []
    add = lambda **k: filas.append({c: k.get(c) for c in COLS})

    for nombre, fam in [("descomposicion_principal.csv", "8.B descomposición (orden del plan)"),
                        ("descomposicion_orden_programa_primero.csv", "8.B descomposición (programa primero)")]:
        for _, r in _leer(nombre).iterrows():
            add(familia=fam, contraste=f"exceso sobre el azar: {r['nivel']}", resultado="Y",
                estimacion=100 * r["exceso"], ic_inf=100 * r["exceso_ic_inf"], ic_sup=100 * r["exceso_ic_sup"],
                unidades="% de la SC de Y", rollos=r["rollos"], grupos=r["grupos_en_el_nivel"],
                nota=f"observado {100 * r['fraccion_observada']:.1f} %, nulo {100 * r['media_nula']:.1f} %")
    v4 = _leer("descomposicion_v4_periodo.csv")
    for _, r in v4[v4["nivel"].eq(v4["grupo"])].iterrows():
        add(familia="V4 programa vs. periodo", contraste=f"exceso sobre el azar: {r['nivel']}", resultado="Y",
            estimacion=100 * r["exceso"], ic_inf=100 * r["exceso_ic_inf"], ic_sup=100 * r["exceso_ic_sup"],
            unidades="% de la SC de Y", rollos=r["rollos"], grupos=r["grupos_en_el_nivel"])
    for _, r in _leer("asociacion_principal.csv").iterrows():
        add(familia="8.C asociación principal", contraste=f"pendiente de {r['variable']}", resultado="Y",
            estimacion=r["coef"], ic_inf=r["ic_inf"], ic_sup=r["ic_sup"], unidades="kN por unidad", p=r["p"],
            rollos=r["rollos"], grupos=r["grupos_cluster"], nota=f"R² parcial {r['r2_parcial']:.5f}")
    for _, r in _leer("indicadores_secundarios.csv").iterrows():
        add(familia="Indicadores secundarios", contraste=f"pendiente de {r['variable']}", resultado=r["resultado"],
            estimacion=r["coef"], ic_inf=r["ic_inf"], ic_sup=r["ic_sup"], unidades="por unidad de la exposición",
            p=r["p"], rollos=r["rollos"], grupos=r["grupos_cluster"])
    for _, r in _leer("pendientes_por_producto.csv").iterrows():
        add(familia="8.D heterogeneidad por producto", contraste=f"pendiente de corona en {r['producto']}",
            resultado="Y", estimacion=r["coef"], ic_inf=r["ic_inf"], ic_sup=r["ic_sup"], unidades="kN por pp",
            p=r["p"], q_bh=r["q_bh"], rollos=r["rollos"], grupos=r["programas"], nota=r["tipo"])
    nc = _leer("control_negativo.csv")
    for _, r in nc[nc["variable"].eq("inclusiones")].iterrows():
        add(familia="V1 control negativo", contraste=f"{r['variable']} ({r['modelo']})", resultado="Y",
            estimacion=r["coef"], ic_inf=r["ic_inf"], ic_sup=r["ic_sup"], unidades="kN", p=r["p"],
            rollos=r["rollos"], grupos=r["grupos_cluster"])
    for _, r in _leer("robustez_multiverso.csv").iterrows():
        add(familia="V3 robustez: pendiente de corona", contraste=f"{r['robustez']}: {r['alternativa']} — pendiente de corona", resultado="Y",
            estimacion=r["coef"], ic_inf=r["ic_inf"], ic_sup=r["ic_sup"], unidades="kN por pp", p=r["p"],
            rollos=r["rollos"], grupos=r["grupos"])
        add(familia="V3 robustez: exceso del grupo − producto", contraste=f"{r['robustez']}: {r['alternativa']} — exceso grupo − producto", resultado="Y",
            estimacion=100 * (r["exceso_grupo"] - r["exceso_producto"]), unidades="puntos de % de la SC",
            rollos=r["rollos_descomp"], nota=f"grupo {100 * r['exceso_grupo']:.1f} %, producto {100 * r['exceso_producto']:.1f} %")
    ch = pd.read_csv(TABLAS_DIR / "sensibilidad_cinelli_hazlett.csv", index_col=0).iloc[:, 0]
    add(familia="10 confusión no medida", contraste="valor de robustez RV (q = 1) de la pendiente de corona", resultado="Y",
        estimacion=100 * ch["RV_q1"], unidades="% de varianza residual",
        nota=f"referencia producto: R² parcial con corona {100 * ch['r2_D_ref']:.1f} %, con Y {100 * ch['r2_Y_ref']:.1f} %; "
             f"un confusor {ch['k_que_anula']:.3f} veces tan fuerte como el producto la anula")
    pr = _leer("prediccion_resumen.csv")
    for _, r in pr.iterrows():
        add(familia="8.E predictivo", contraste=f"{r['esquema']}: MAE modelo − línea base", resultado="Y",
            estimacion=r["MAE_dif_mean"], unidades="kN (media entre particiones)",
            nota=f"DE entre particiones {r['MAE_dif_std']:.2f}; mejora en {r['particiones_donde_modelo_mejora_MAE']} de {r['particiones']}")
        add(familia="8.E predictivo", contraste=f"{r['esquema']}: R² modelo − línea base", resultado="Y",
            estimacion=r["R2_dif_mean"], unidades="R²", nota=f"DE entre particiones {r['R2_dif_std']:.3f}")
    ef_ruta = TABLAS_DIR / "experimento_efecto_recentrado.csv"
    if ef_ruta.exists():
        ef = pd.read_csv(ef_ruta)
        for col, nombre in [("global", "recentrado global"), ("por_tipo", "recentrado por tipo de material"),
                            ("por_producto_dimension", "recentrado por producto × dimensión")]:
            dif = ef["receta_vigente"] - ef[col]
            add(familia="12 experimento: tamaño del efecto", contraste=f"|Y| con receta vigente − |Y| con {nombre}",
                resultado="|Y|", estimacion=dif.mean(), unidades="kN (media de 5 particiones agrupadas)",
                nota=f"DE entre particiones {dif.std():.2f}")
        dif = ef["global"] - ef["por_producto_dimension"]
        add(familia="12 experimento: tamaño del efecto", contraste="lo que agrega diferenciar por producto al recentrado global",
            resultado="|Y|", estimacion=dif.mean(), unidades="kN (media de 5 particiones agrupadas)",
            nota=f"DE entre particiones {dif.std():.2f}")
    if ampliada:
        _ampliar(add)
    t = pd.DataFrame(filas, columns=COLS)
    t.insert(0, "id", range(1, len(t) + 1))
    t.to_csv(TABLAS_DIR / "contrastes_completos.csv", index=False)
    tabla_resumen(t)
    return t


UNIDAD = {"y_corr": "kN", "abs_y": "kN", "d_inspector": "pp", "d_enrollado": "pp", "d_retenido": "pp", "d_fisico": "pp",
          "d_marca_corre": "pp"}


def _ampliar(add) -> None:
    """Contrastes de los notebooks 11–13 (bitácora v2.0 a v2.2)."""
    def descomp(nombre, fam, por, resultado_fijo=None):
        d = _leer(nombre)
        if resultado_fijo:
            d = d.assign(resultado=resultado_fijo)
        for _, r in d.iterrows():
            add(familia=fam, contraste=f"exceso sobre el azar: {r['nivel']} ({r[por]})", resultado=r["resultado"],
                estimacion=100 * r["exceso"], ic_inf=100 * r.get("exceso_ic_inf", float("nan")),
                ic_sup=100 * r.get("exceso_ic_sup", float("nan")), unidades="% de la SC del resultado",
                rollos=r["rollos"], grupos=r["grupos_en_el_nivel"])

    descomp("h_descomposicion_llegada.csv", "8.H descomposición de la condición de llegada", "orden")
    descomp("integrada_descomposicion.csv", "8.G descomposición de resultados del Skinpass", "ultimo_nivel")
    descomp("integrada_fisico_descomposicion.csv", "8.G post hoc: descomposición del defecto físico", "ultimo_nivel", "d_fisico")

    def contr(nombre, fam, extra=None, filtro=None):
        d = _leer(nombre)
        if filtro is not None:
            d = d[filtro(d)]
        for _, r in d.iterrows():
            sufijo = f" [{r[extra]}]" if extra else ""
            add(familia=fam, contraste=f"{r['exposicion']} → {r['resultado']}{sufijo}", resultado=r["resultado"],
                estimacion=r["efecto"], ic_inf=r["ic_inf"], ic_sup=r["ic_sup"],
                unidades=UNIDAD.get(r["resultado"], "") + " por unidad de la exposición", p=r["p"], q_bh=r.get("q_bh"),
                rollos=r["rollos"], grupos=r.get("programas"))

    contr("integrada_principal.csv", "8.G contrastes principales (criterios de llegada)")
    contr("integrada_continuas.csv", "8.G contrastes secundarios (mediciones continuas)")
    contr("integrada_control_negativo.csv", "8.G control negativo (inclusiones)")
    contr("integrada_robustez.csv", "8.G robustez (seis alternativas; la de cortes, en dos variantes)", extra="alternativa")
    contr("integrada_arrastre.csv", "8.G arrastre: retenido ajustando por el MC4", extra="ajuste",
          filtro=lambda d: d["ajuste"].ne("sin ajuste"))
    contr("integrada_fisico_contrastes.csv", "8.G post hoc: defecto físico", extra="familia")
    contr("integrada_solo_celdas_con_defecto.csv", "8.G post hoc: solo celdas con algún defecto")
    if (TABLAS_DIR / "integrada_dos_agrupaciones.csv").exists():
        contr("integrada_dos_agrupaciones.csv", "8.G post hoc: errores agrupados por las dos tandas", extra="familia")
    if (TABLAS_DIR / "integrada_dentro_tanda_mc4.csv").exists():
        contr("integrada_dentro_tanda_mc4.csv", "8.G post hoc: dentro de la misma tanda del MC4", extra="familia")
    for _, r in _leer("integrada_comprobacion_enrollado.csv").iterrows():
        add(familia="8.G exploratorio: resultado de la comprobación de enrollado", contraste=f"{r['criterio']} → la marca se corre",
            resultado="d_marca_corre", estimacion=r["efecto_dentro_de_celda_pp"], ic_inf=r["ic_inf"], ic_sup=r["ic_sup"],
            unidades="pp", p=r["p"], rollos=r["rollos_en_la_regresion"])
    for _, r in _leer("h_logistica.csv").iterrows():
        add(familia="8.H regresión logística (comprobación)", contraste=f"{r['exposicion']} → {r['resultado']}",
            resultado=r["resultado"], estimacion=r["dif_pp"], ic_inf=r["ic_inf"], ic_sup=r["ic_sup"],
            unidades="pp (diferencia promedio de probabilidad)", rollos=r["rollos"],
            nota=f"IC por remuestreo de programas ({int(r['replicas'])} réplicas)")
    for nombre, fam in [("h_auditoria_arboles.csv", "8.H auditoría de etiquetas con árboles"),
                        ("h_auditoria_arboles_post_hoc.csv", "8.H auditoría de etiquetas (casos post hoc)")]:
        for _, r in _leer(nombre).iterrows():
            add(familia=fam, contraste=f"{r['etiqueta']} ← {r['columnas']}", resultado=r["caso"], estimacion=r["F1"],
                unidades="F1 fuera de muestra", rollos=r["rollos"],
                nota=f"precisión {r['precision']:.3f}, exhaustividad {r['exhaustividad']:.3f}, exactitud {r['exactitud']:.3f} "
                     f"(clase mayoritaria {r['exactitud_clase_mayoritaria']:.3f}); regla: {'sí' if r['es_regla'] else 'no'}")
    pv = _leer("prediccion_v2_bloques.csv")
    for (esq, mod), g in pv.groupby(["esquema", "modelo"], sort=False):
        add(familia="8.F predicción v2 (bloques de variables)", contraste=f"{esq}: {mod}", resultado="Y",
            estimacion=g["MAE"].mean(), unidades="kN (error absoluto medio)",
            nota=f"{len(g)} particiones; DE {g['MAE'].std():.2f}" if len(g) > 1 else "1 partición")


def tabla_resumen(t: pd.DataFrame) -> None:
    """Resumen por familia para el Anexo C (cada renglón de la tabla completa está en el CSV)."""
    filas = []
    for fam, g in t.groupby("familia", sort=False):
        con_ic = g.dropna(subset=["ic_inf", "ic_sup"])
        excl = int(((con_ic["ic_sup"] < 0) | (con_ic["ic_inf"] > 0)).sum()) if len(con_ic) else None
        qmin = g["q_bh"].min() if g["q_bh"].notna().any() else None
        filas.append((fam, len(g), g["estimacion"].min(), g["estimacion"].max(),
                      f"{excl} de {len(con_ic)}" if excl is not None else "--",
                      f"{qmin:.2f}" if qmin is not None else "--",
                      str(g["unidades"].iloc[0]) if g["unidades"].nunique() == 1 else "kN o pp, según el resultado"))
    lineas = [r"\begin{tabular}{L{5.8cm}rrrlrL{4.0cm}}", r"\toprule",
              r"Familia & $n$ & Mín. & Máx. & IC excluye 0 & $q_{\min}$ & Unidades \\", r"\midrule"]
    for fam, n, lo, hi, ex, q, u in filas:
        esc = lambda s: s.replace("%", r"\%").replace("_", r"\_").replace("|", r"$|$").replace("−", "$-$")
        num = lambda v: f"{v:,.2f}".replace("-", "−")
        lineas.append(f"{esc(fam)} & {n} & {num(lo)} & {num(hi)} & {ex} & {q} & {esc(u)} \\\\")
    lineas += [r"\bottomrule", r"\end{tabular}"]
    (TABLAS_DIR / "tabla_contrastes_resumen.tex").write_text("\n".join(lineas) + "\n", encoding="utf-8")
