#!/usr/bin/env python3
"""Оправка для згинання елементів Moxon (CadQuery).
Запуск: python3 moxon_bend_jig.py [f_МГц] [d_дроту_мм]
Передня грань форми — рефлектор (П), задня грань з упором по центру — половини вібратора (Г)."""
import math, sys, os
import cadquery as cq
from moxon_calc import moxon

F = float(sys.argv[1]) if len(sys.argv) > 1 else 433.65
WD = float(sys.argv[2]) if len(sys.argv) > 2 else 1.78
dim, _ = moxon(F, WD)
A, B, C, D, E = (dim[k] for k in "ABCDE")

R_C = 3.0            # радіус згину по осі дроту (як у рамі)
FEED_GAP = 4.0
T = 4.0              # товщина основи
FH = 6.0             # висота форми над основою
W = 24.0             # глибина форми
CH = WD + 0.4        # ширина каналу між формою і бортиком
FENCE_W, FENCE_H, FENCE_HALF = 5.0, 4.0, 95.0
SIDE, FRONT, BACK = 7.0, 12.0, 28.0   # поля основи
BED = 245.0

hx = A / 2 - WD / 2          # бічна грань форми (внутрішній бік хвоста)
r_in = R_C - WD / 2


def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


def make_jig():
    px = A / 2 + SIDE
    j = cq.Workplane("XY").add(box(-px, px, -FRONT, W + BACK, 0, T))
    form = cq.Workplane("XY").box(2 * hx, W, FH + 0.2, centered=(True, False, False)).translate((0, 0, T - 0.2)).edges("|Z").fillet(r_in)
    j = j.union(form)
    j = j.union(box(-FENCE_HALF, FENCE_HALF, -CH - FENCE_W, -CH, T - 0.1, T + FENCE_H))            # передній бортик
    j = j.union(box(-FENCE_HALF, FENCE_HALF, W + CH, W + CH + FENCE_W, T - 0.1, T + FENCE_H))      # задній бортик
    j = j.union(box(-FEED_GAP / 2, FEED_GAP / 2, W - 0.1, W + CH + 0.1, T - 0.1, T + FENCE_H))     # упор точки живлення
    # риски довжини хвостів: рефлектор (D) і вібратор (B), по обидва боки
    y_ref = -WD / 2 + D
    y_drv = W + WD / 2 - B
    for s in (-1, 1):
        xa, xb = sorted((s * (hx + 0.2), s * (px + 1)))
        for y in (y_ref, y_drv):
            j = j.cut(box(xa, xb, y - 0.3, y + 0.3, T - 0.7, T + 1))
    # отвори для кріплення до столу (шуруп 4 мм, потай)
    for x in (-70, 70):
        j = j.cut(cq.Solid.makeCylinder(2.3, T + FH + 2, cq.Vector(x, W / 2, -1), cq.Vector(0, 0, 1)))
        j = j.cut(cq.Solid.makeCone(4.6, 2.3, 2.3, cq.Vector(x, W / 2, T + FH - 2.3), cq.Vector(0, 0, 1)))
    return j, y_ref, y_drv


if __name__ == "__main__":
    os.makedirs("out", exist_ok=True)
    jig, y_ref, y_drv = make_jig()
    best = None
    for ang in [a / 2 for a in range(0, 181)]:
        bb = jig.rotate((0, 0, 0), (0, 0, 1), ang).val().BoundingBox()
        m = max(bb.xlen, bb.ylen)
        if best is None or m < best[0]:
            best = (m, ang, bb.xlen, bb.ylen)
    bb = jig.val().BoundingBox()
    print(f"A={A:.1f} B={B:.1f} D={D:.1f}; оправка {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} мм; поворот {best[1]}° -> {best[2]:.1f} x {best[3]:.1f} (стіл {BED})")
    print(f"valid={jig.val().isValid()} solids={len(jig.solids().vals())} V={jig.val().Volume()/1000:.1f} см3")
    print(f"ширина форми {2*hx:.2f} мм (= A - d), радіус кутів {r_in:.2f} мм; риска рефлектора y={y_ref:.1f}, вібратора y={y_drv:.1f}")
    k = 2 * R_C - math.pi * R_C / 2
    print(f"заготовки: рефлектор {A + 2*D - 2*k:.1f} мм, половина вібратора {A/2 - FEED_GAP/2 + B - k:.1f} мм")
    cq.exporters.export(jig.rotate((0, 0, 0), (0, 0, 1), best[1]), "out/moxon_bend_jig.stl", tolerance=0.01, angularTolerance=0.1)
    cq.exporters.export(jig, "out/moxon_bend_jig.step")
    try:
        import cairosvg
        for n, d in (("iso", (0.4, -1, 0.9)), ("end", (1, -0.7, 0.8))):
            o = jig if n == "iso" else jig.intersect(cq.Workplane("XY").add(box(60, 140, -20, 60, -1, 20)))
            cq.exporters.export(o, f"/tmp/bend_{n}.svg", opt={"width": 900, "height": 500, "projectionDir": d, "showAxes": False, "showHidden": False, "strokeWidth": 0.4})
            cairosvg.svg2png(url=f"/tmp/bend_{n}.svg", write_to=f"/tmp/bend_{n}.png", background_color="white")
    except Exception as e:
        print("render skipped", e)
