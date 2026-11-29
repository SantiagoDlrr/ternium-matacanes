"""Mapa del proceso MC4 → Skinpass y diagrama causal del artículo final (plan, sección 6).

Se dibujan al tamaño de impresión (7.0 in de ancho, letra ≥ 7.5 pt) para atender la
observación de la Entrega I sobre la letra pequeña. Las figuras de la Entrega I
(``src/diagramas.py``) se conservan sin cambios para que los notebooks 01–06 sigan
reproduciendo esa entrega.
"""
from __future__ import annotations

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

from .visualizacion import ANCHO_DOBLE, AZUL, GRIS, NARANJA, ROJO, VERDE

# ---------------------------------------------------------------------------- mapa del proceso
ETAPAS = [
    # (nombre, línea, datos que usamos)
    ("Horno y\ndesbaste", "MC4", "Producto y dimensión\npedidos (norma, grado,\nespesor y ancho)"),
    ("Tren acabador\nF1–F7", "MC4", "Corona y cuña de\nsalida; espesor;\ntanda del MC4"),
    ("Mesa de\nenfriamiento\ny enrollado", "MC4", "T. de enrollado;\ndefectos y dictamen\ndel MC4"),
    ("Skinpass de\nPesquería", "SKP", "Preset y bending real;\ntanda del Skinpass;\ndefectos y retención"),
    ("Decapado y\nlaminado en frío", "OTRO", "Sin datos (solo la\nruta teórica)"),
]


def mapa_proceso_skp(n_mc4: int = 149_734, n_skp: int = 58_786, desfase_h: float = 125.0, pct_liga: float | None = None):
    fig, ax = plt.subplots(figsize=(ANCHO_DOBLE, 2.45), layout="none")
    fig.subplots_adjust(0.005, 0.005, 0.995, 0.995)
    ax.set_xlim(0, 10)
    ax.set_ylim(-0.05, 3.65)
    ax.axis("off")
    w, h, y0 = 1.62, 0.95, 1.8
    xs = [0.12 + i * 2.0 for i in range(len(ETAPAS))]
    colores = {"MC4": AZUL, "SKP": NARANJA, "OTRO": GRIS}
    for i, (x, (nombre, linea, datos)) in enumerate(zip(xs, ETAPAS)):
        c = colores[linea]
        ax.add_patch(FancyBboxPatch((x, y0), w, h, boxstyle="round,pad=0.03", fc="white", ec=c,
                                    lw=1.4, ls="--" if linea == "OTRO" else "-"))
        ax.text(x + w / 2, y0 + h / 2, nombre, ha="center", va="center", fontsize=8.4, weight="bold",
                color="black" if linea != "OTRO" else GRIS)
        ax.text(x + w / 2, y0 - 0.12, datos, ha="center", va="top", fontsize=8, color="black" if linea != "OTRO" else GRIS, linespacing=1.15)
        if i < len(ETAPAS) - 1:
            ax.add_patch(FancyArrowPatch((x + w + 0.04, y0 + h / 2), (xs[i + 1] - 0.04, y0 + h / 2),
                                         arrowstyle="-|>", mutation_scale=11, color="black", lw=1.1))
    # bandas de fuente de datos
    def banda(x0, x1, texto, c):
        ax.add_patch(FancyBboxPatch((x0, 2.98), x1 - x0, 0.6, boxstyle="round,pad=0.02",
                                    fc=c, ec="none", alpha=0.13))
        ax.text((x0 + x1) / 2, 3.28, texto, ha="center", va="center", fontsize=8, color="black",
                linespacing=1.1)
    banda(xs[0], xs[2] + w, f"MC4, 2025: 24 archivos quincenales, {n_mc4:,} rollos", AZUL)
    banda(xs[3] - 0.05, xs[3] + w + 0.05, f"Skinpass, 2025: 12 meses,\n{n_skp:,} registros", NARANJA)
    # llave de unión y desfase (pie de la figura)
    liga = f" Liga el {pct_liga:.1f} % de los registros del Skinpass." if pct_liga else ""
    ax.text(5.0, 0.0, f"Unión por rollo: Material Salida (MC4) = Material Entrada (Skinpass).\n{liga.strip()} "
            f"Tiempo mediano entre el MC4 y el Skinpass: {desfase_h:.0f} h.", ha="center", va="bottom", fontsize=8,
            color="black", linespacing=1.2)
    return fig


# ---------------------------------------------------------------------------- diagrama causal
X1, X2, X3, X4 = 1.05, 3.45, 5.95, 8.45
NODOS = {
    # clave: (x, y, texto, estilo). El periodo va aparte, como una banda arriba (influye en casi todo).
    "pedido": (X2, 4.6, "Pedido: producto\ny dimensión", "obs"),
    "prog": (X3, 4.6, "Tanda del Skinpass\n(rodillo de trabajo,\noperador)", "obs"),
    "preset": (X4, 4.6, "Preset de bending\n(receta)", "obs"),
    "tandamc4": (X1, 2.85, "Tanda del MC4\n(rodillos y estado\ndel molino)", "obs"),
    "llegada": (X2, 2.85, "Condición de llegada:\ncorona, cuña y\ntemperatura", "expo"),
    "planeza": (X3, 2.85, "Planeza de entrada\nal Skinpass", "no_obs"),
    "bend": (X4, 2.85, "Corrección de bending\n(lazo automático)\nY = real − preset", "resultado"),
    "inclus": (X1, 1.15, "Inclusiones del acero\n(control negativo)", "obs"),
    "etiqmc4": (X2, 1.15, "Etiquetas del MC4:\ndefectos automáticos\ny dictamen", "posterior"),
    "planezasal": (X3, 1.15, "Planeza de salida\ndel Skinpass", "no_obs"),
    "etiqskp": (X4, 1.15, "Etiquetas del Skinpass:\ndefecto de inspector\ny retenido", "posterior"),
}
ARISTAS = [
    # (origen, destino, tipo)  tipo: conf | expo | normal | noobs
    ("pedido", "llegada", "conf"), ("pedido", "preset", "conf", "arriba"), ("pedido", "prog", "normal"),
    ("prog", "preset", "normal"), ("prog", "bend", "normal"), ("preset", "bend", "normal"),
    ("tandamc4", "llegada", "normal"), ("tandamc4", "planeza", "noobs", "abajo"),
    ("llegada", "planeza", "expo"), ("planeza", "bend", "expo"),
    ("llegada", "etiqmc4", "normal"), ("inclus", "etiqmc4", "normal"), ("etiqmc4", "etiqskp", "normal", "abajo"),
    ("bend", "planezasal", "noobs"), ("planezasal", "etiqskp", "noobs"),
]
Y_BANDA = 6.3   # centro de la banda del periodo
ESTILOS = {
    "obs": dict(fc="white", ec="black", ls="-"),
    "no_obs": dict(fc="#e9e9e9", ec=GRIS, ls="--"),
    "expo": dict(fc="#dce8f5", ec=AZUL, ls="-"),
    "expo2": dict(fc="#eef3f9", ec=AZUL, ls="-"),
    "resultado": dict(fc="#fdebd3", ec=NARANJA, ls="-"),
    "posterior": dict(fc="#fff7ec", ec=NARANJA, ls=":"),
    "simul": dict(fc="#f4f4f4", ec="black", ls="-."),
}


def diagrama_causal_final():
    fig, ax = plt.subplots(figsize=(ANCHO_DOBLE, 4.45), layout="none")
    fig.subplots_adjust(0.005, 0.005, 0.995, 0.995)
    ax.set_xlim(-0.15, 10.05)
    ax.set_ylim(-0.95, 6.62)
    ax.axis("off")
    W, H = 2.0, 0.98
    caja = {}
    for k, (x, y, t, est) in NODOS.items():
        st = ESTILOS[est]
        ax.add_patch(FancyBboxPatch((x - W / 2, y - H / 2), W, H, boxstyle="round,pad=0.03",
                                    fc=st["fc"], ec=st["ec"], ls=st["ls"], lw=1.3))
        ax.text(x, y, t, ha="center", va="center", fontsize=8, linespacing=1.12,
                weight="bold" if est in ("expo", "resultado") else "normal")
        caja[k] = (x, y)

    def borde(a, b):
        (xa, ya), (xb, yb) = caja[a], caja[b]
        dx, dy = xb - xa, yb - ya
        fa = min(abs((W / 2 + 0.05) / dx) if dx else 9, abs((H / 2 + 0.05) / dy) if dy else 9)
        fb = min(abs((W / 2 + 0.07) / dx) if dx else 9, abs((H / 2 + 0.07) / dy) if dy else 9)
        return (xa + dx * fa, ya + dy * fa), (xb - dx * fb, yb - dy * fb)

    estilo_arista = {
        "conf": dict(color=ROJO, lw=1.6, ls="-"),
        "expo": dict(color=AZUL, lw=2.0, ls="-"),
        "normal": dict(color="black", lw=1.0, ls="-"),
        "noobs": dict(color=GRIS, lw=1.1, ls="--"),
        "simul": dict(color="black", lw=1.0, ls="-."),
    }
    for arista in ARISTAS:
        a, b, tipo = arista[:3]
        arco = arista[3] if len(arista) > 3 else None
        e = estilo_arista[tipo]
        flecha = "<|-|>" if tipo == "simul" else "-|>"
        if arco:
            (xa, ya), (xb, yb) = caja[a], caja[b]
            s = 1 if arco == "arriba" else -1
            p0 = (xa + 0.35, ya + s * (H / 2 + 0.04))
            p1 = (xb - 0.35, yb + s * (H / 2 + 0.06))
            cs = f"arc3,rad={-0.18 * s}"
        else:
            p0, p1 = borde(a, b)
            cs = "arc3,rad=0"
        ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle=flecha, mutation_scale=10, color=e["color"],
                                     lw=e["lw"], ls=e["ls"], connectionstyle=cs))
    # banda del periodo: influye en la mezcla de pedidos, en las tandas de las dos líneas y en lo que se registra
    ax.add_patch(FancyBboxPatch((0.05, Y_BANDA - 0.25), 9.4, 0.5, boxstyle="round,pad=0.03", fc="white", ec="black", lw=1.3))
    ax.text(4.75, Y_BANDA, "Periodo (mes): cambia la mezcla de pedidos, el estado de las dos líneas y lo que se registra",
            ha="center", va="center", fontsize=8)
    rojo = estilo_arista["conf"]
    for clave in ("tandamc4", "pedido", "prog"):
        x, y = caja[clave]
        ax.add_patch(FancyArrowPatch((x, Y_BANDA - 0.31), (x, y + H / 2 + 0.07), arrowstyle="-|>", mutation_scale=10,
                                     color=rojo["color"], lw=rojo["lw"]))
    xs, ys = caja["etiqskp"]   # hacia las etiquetas del Skinpass, por el margen derecho
    ax.plot([9.45 + 0.03, 9.8, 9.8], [Y_BANDA, Y_BANDA, ys], color=rojo["color"], lw=rojo["lw"], solid_capstyle="butt",
            solid_joinstyle="miter")
    ax.add_patch(FancyArrowPatch((9.8, ys), (xs + W / 2 + 0.07, ys), arrowstyle="-|>", mutation_scale=10,
                                 color=rojo["color"], lw=rojo["lw"], shrinkA=0))
    # leyenda: cajas (fila 1) y flechas (fila 2)
    ley = [("observado", "obs"), ("no medido", "no_obs"), ("condición de llegada", "expo"),
           ("lo que el Skinpass corrige", "resultado"), ("etiqueta de calidad", "posterior")]
    for i, (texto, est) in enumerate(ley):
        st = ESTILOS[est]
        x = [-0.05, 1.5, 3.05, 5.35, 8.05][i]
        ax.add_patch(FancyBboxPatch((x, -0.62), 0.22, 0.2, boxstyle="round,pad=0.01", fc=st["fc"],
                                    ec=st["ec"], ls=st["ls"]))
        ax.text(x + 0.3, -0.52, texto, fontsize=7.8, va="center")
    ley2 = [("cerrado al comparar dentro de producto, dimensión y mes", "conf"),
            ("lo que se contrasta", "expo"), ("pasa por algo no medido", "noobs")]
    for i, (texto, tipo) in enumerate(ley2):
        e = estilo_arista[tipo]
        x = [-0.05, 5.35, 7.45][i]
        ax.add_patch(FancyArrowPatch((x, -0.85), (x + 0.4, -0.85), arrowstyle="-|>", mutation_scale=9,
                                     color=e["color"], lw=e["lw"], ls=e["ls"]))
        ax.text(x + 0.5, -0.85, texto, fontsize=7.8, va="center")
    return fig


if __name__ == "__main__":  # python -m src.diagramas_final
    import matplotlib

    matplotlib.use("Agg")
    from .visualizacion import estilo_articulo, guardar_articulo

    estilo_articulo()
    print(guardar_articulo(mapa_proceso_skp(), "mapa_proceso"))
    print(guardar_articulo(diagrama_causal_final(), "diagrama_causal"))
