#!/usr/bin/env python3
"""Параметрична рама Moxon для 3D-друку (CadQuery).
Запуск:  python3 moxon_cad.py [f_МГц] [d_дроту_мм] [d_коаксіалу_мм]
Координати: X — вздовж елементів (A), Y — вздовж буму (випромінювання в бік -Y), Z — вгору від столу.
"""
import math, sys, os
import cadquery as cq
from moxon_calc import moxon

F = float(sys.argv[1]) if len(sys.argv) > 1 else 433.65
WD = float(sys.argv[2]) if len(sys.argv) > 2 else 1.78      # діаметр голого дроту
CONN_HOLE = float(sys.argv[3]) if len(sys.argv) > 3 else 6.6   # отвір під роз'єм у задній стінці коробки (SMA bulkhead 1/4"-36 = 6.6)
OUT = "out"

dim, lam = moxon(F, WD)
A, B, C, D, E = (dim[k] for k in "ABCDE")

# --- конструктивні параметри ---
H = 10.0          # висота рами
ZW = 7.0          # вісь дроту над столом
FEED_GAP = 4.0    # зазор у точці живлення
R_HOLE = (WD + 0.25) / 2      # канал під дріт
SLOT_W = WD - 0.25            # вхід каналу (защіпка)
ARM_W = 12.0
BOOM_W = 18.0
TIP_AIR = 10.0    # повітря від кінчика дроту до найближчого пластику (вздовж дроту)
FING_L = 8.0     # довжина затискача вздовж дроту
SPINE_OFF, SPINE_W, FING_OUT = 12.0, 8.0, 4.0   # вилка: відступ спинки від осі дроту, її ширина, виліт за дріт
BOX_X, BOX_H, BOX_WALL, BOX_FLOOR = 36.0, 24.0, 2.4, 3.0
BOX_Y0, BOX_Y1 = -13.0, 32.4     # коробка живлення: передня і задня стінки (задня зона — балун на кільці та роз'єм)
CONN_Z = 16.0                    # вісь роз'єму над столом (вище буму)
# кільце балуна: 4-й аргумент "ODxIDxH" (типово FT-50A-61: 12.7x7.92x6.35)
RING_OD, RING_ID, RING_H = (float(v) for v in (sys.argv[4] if len(sys.argv) > 4 else "12.7x7.92x6.35").lower().split("x"))
CABLE_D = 2.5                    # кабель обмотки балуна (RG-316)
RING_Y = 15.0                    # центр гнізда під кільце
RING_SEAT = RING_OD + 2 * CABLE_D + 1.0   # внутрішній діаметр гнізда (кільце з витками кабелю + 1 мм)
TAIL = 62.0       # від рефлектора до центру кріпильної площадки
TAB = 50.0
HOLE_PITCH = 30.0
M4 = 4.4
BED = 245.0       # Qidi Q1 Pro


def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


def cyl(p, d, r, h):
    return cq.Solid.makeCylinder(r, h, cq.Vector(*p), cq.Vector(*d))


def prism(pts, vec):
    w = cq.Wire.makePolygon([cq.Vector(*p) for p in pts], close=True)
    return cq.Solid.extrudeLinear(cq.Face.makeFromWires(w), cq.Vector(*vec))


def W(s):
    return cq.Workplane("XY").add(s)


def keyhole_y(xc, y0, y1, ztop):
    return [cyl((xc, y0, ZW), (0, 1, 0), R_HOLE, y1 - y0),
            box(xc - SLOT_W / 2, xc + SLOT_W / 2, y0, y1, ZW, ztop + 1)]


def keyhole_x(yc, x0, x1, ztop):
    return [cyl((x0, yc, ZW), (1, 0, 0), R_HOLE, x1 - x0),
            box(x0, x1, yc - SLOT_W / 2, yc + SLOT_W / 2, ZW, ztop + 1)]


def make_frame():
    yc = B + C / 2
    by0, by1 = B - TIP_AIR - FING_L, B + C + TIP_AIR + FING_L
    tab_y = E + TAIL
    xs = A / 2 - SPINE_OFF   # зовнішня грань спинки вилки
    f = W(box(-xs, xs, yc - ARM_W / 2, yc + ARM_W / 2, 0, H))
    f = f.union(box(-BOOM_W / 2, BOOM_W / 2, 0, tab_y - TAB / 2 + 1, 0, H))
    f = f.union(box(-TAB / 2, TAB / 2, tab_y - TAB / 2, tab_y + TAB / 2, 0, H))
    f = f.union(box(-BOX_X / 2, BOX_X / 2, BOX_Y0, BOX_Y1, 0, BOX_H))
    for s in (-1, 1):
        xa, xb = sorted((s * (xs - SPINE_W), s * xs))
        f = f.union(box(xa, xb, by0, by1, 0, H))                      # спинка
        xa, xb = sorted((s * xs, s * (A / 2 + FING_OUT)))
        f = f.union(box(xa, xb, by0, by0 + FING_L, 0, H))             # затискач хвоста вібратора
        f = f.union(box(xa, xb, by1 - FING_L, by1, 0, H))             # затискач хвоста рефлектора
    # косинки
    g = 14.0
    bw, aw = BOOM_W / 2, ARM_W / 2
    for sx in (-1, 1):
        for sy in (-1, 1):
            f = f.union(prism([(sx * bw, yc + sy * aw, 0), (sx * (bw + g), yc + sy * aw, 0),
                               (sx * bw, yc + sy * (aw + g), 0)], (0, 0, H)))
        f = f.union(prism([(sx * bw, tab_y - TAB / 2, 0), (sx * TAB / 2, tab_y - TAB / 2, 0),
                           (sx * bw, tab_y - TAB / 2 - (TAB / 2 - bw), 0)], (0, 0, H)))
        ax = xs - SPINE_W
        for sy in (-1, 1):
            f = f.union(prism([(sx * ax, yc + sy * aw, 0), (sx * (ax - 10), yc + sy * aw, 0),
                               (sx * ax, yc + sy * (aw + 10), 0)], (0, 0, H)))

    cuts = []
    # вилки: канали лише в затискачах, кінчики дроту висять у повітрі
    for s in (-1, 1):
        xc = s * A / 2
        cuts += keyhole_y(xc, by0 - 1, by0 + FING_L + 1, H)
        cuts += keyhole_y(xc, by1 - FING_L - 1, by1 + 1, H)
    # рефлектор через бум
    cuts += keyhole_x(E, -BOOM_W / 2 - 1, BOOM_W / 2 + 1, H)
    # порожнина коробки живлення
    ix = BOX_X / 2 - BOX_WALL
    cuts.append(box(-ix, ix, BOX_Y0 + BOX_WALL, BOX_Y1 - BOX_WALL, BOX_FLOOR, BOX_H + 1))
    # отвір під роз'єм (SMA bulkhead) у задній стінці
    cuts.append(cyl((0, BOX_Y1 - BOX_WALL - 1, CONN_Z), (0, 1, 0), CONN_HOLE / 2, BOX_WALL + 2))
    # прорізи під стяжки вздовж буму
    for y in (62.0, 78.0, E + 14.0):
        for s in (-1, 1):
            cuts.append(box(s * 5.5 - 1.1, s * 5.5 + 1.1, y - 2.2, y + 2.2, -1, H + 1))
    # отвори площадки
    for sx in (-1, 1):
        for sy in (-1, 1):
            cuts.append(cyl((sx * HOLE_PITCH / 2, tab_y + sy * HOLE_PITCH / 2, -1), (0, 0, 1), M4 / 2, H + 2))
    for c in cuts:
        f = f.cut(c)

    # п'єдестали під дріт усередині коробки + прорізи в стінках
    for s in (-1, 1):
        xa, xb = sorted((s * 7.0, s * ix))
        f = f.union(box(xa, xb, -3, 3, BOX_FLOOR - 0.1, ZW + 1.2))
    # гніздо під кільце балуна: низький бортик на підлозі задньої зони
    seat = W(cyl((0, RING_Y, BOX_FLOOR - 0.1), (0, 0, 1), RING_SEAT / 2 + 1.2, 2.6)).cut(cyl((0, RING_Y, BOX_FLOOR - 1), (0, 0, 1), RING_SEAT / 2, 5))
    seat = seat.cut(box(-3, 3, RING_Y - RING_SEAT, RING_Y + RING_SEAT, 0, 10))      # проходи для кабелю спереду і ззаду
    f = f.union(seat)
    xo = BOX_X / 2 + 1
    for c in keyhole_x(0, -xo, -6.9, BOX_H) + keyhole_x(0, 6.9, xo, BOX_H):
        f = f.cut(c)
    return f


def make_lid():
    """Кришка коробки живлення. Друк пластиною вниз."""
    ix = BOX_X / 2 - BOX_WALL - 0.2
    ya, yb = BOX_Y0 + BOX_WALL + 0.2, BOX_Y1 - BOX_WALL - 0.2
    l = W(box(-BOX_X / 2, BOX_X / 2, BOX_Y0, BOX_Y1, 0, 2))
    lip = W(box(-ix, ix, ya, yb, 2, 4)).cut(box(-ix + 1.6, ix - 1.6, ya + 1.6, yb - 1.6, 1, 5))
    l = l.union(lip)
    fl = BOX_H - (ZW + WD / 2 + 0.15)
    fw = SLOT_W - 0.25
    for s in (-1, 1):
        xa, xb = sorted((s * (BOX_X / 2 - BOX_WALL - 0.2), s * BOX_X / 2))
        l = l.union(box(xa, xb, -fw / 2, fw / 2, 2, 2 + fl))
    return l


def make_tip_cap():
    """Накладка затискача (4 шт.). Друк пластиною вниз."""
    c = W(box(-SPINE_OFF, FING_OUT, 0, FING_L, 0, 2.4))
    th = H - ZW - WD / 2 - 0.15
    tw = SLOT_W - 0.25
    return c.union(box(-tw / 2, tw / 2, 1, FING_L - 1, 2.4, 2.4 + th))


def make_jig():
    """Шаблон зазору: вставляється у вилку між затискачами, кінчики дроту впираються в зуб довжиною C.
    Після фіксації дроту знімається."""
    L = C + 2 * TIP_AIR - 0.2
    j = W(box(0, SPINE_OFF + FING_OUT, 0, L, 0, ZW - WD / 2 - 0.6))
    j = j.union(box(0, SPINE_OFF + FING_OUT, (L - C) / 2, (L + C) / 2, 0, H + 6))
    return j


SHELL_OFF = 3.0    # зміщення осі ковпачка назовні від осі дроту
SHELL_T = 1.2      # стінка ковпачка
SHELL_KEY = 3.0    # висота плоскої площадки проти прокручування на кожній половинці
SHELL_KEY_OUT = 0.2  # виступ площадки за кут шестигранника (лишає 0,1 мм до спинки вилки)
SHELL_R = SPINE_OFF + SHELL_OFF - 0.3
SHELL_L = C + 2 * TIP_AIR - 0.4


def make_tip_shell():
    """Половинка герметичного ковпачка на кінчики (4 однакові шт.). Шестигранна призма вздовж дроту,
    роз'єм у площині дроту. Локальні координати: вісь ковпачка = вісь Y, роз'єм z=0, дріт на x=-SHELL_OFF.
    Модель уже в положенні для друку: плоска грань на столі, відкритий бік угору."""
    c30 = math.cos(math.pi / 6)
    R, Ri = SHELL_R, SHELL_R - SHELL_T / c30
    def hexhalf(r, y0, y1, z0):
        return prism([(-r, y0, z0), (r, y0, z0), (r / 2, y0, r * c30), (-r / 2, y0, r * c30)], (0, y1 - y0, 0))
    h = W(hexhalf(R, -SHELL_L / 2, SHELL_L / 2, 0))
    h = h.cut(hexhalf(Ri, -SHELL_L / 2 + SHELL_T, SHELL_L / 2 - SHELL_T, -0.1))
    h = h.cut(cyl((-SHELL_OFF, -SHELL_L / 2 - 1, 0), (0, 1, 0), (WD + 0.3) / 2, SHELL_L + 2))
    # площадка проти прокручування: плоска грань, що лягає на спинку вилки (і місце для зварювання ацетоном)
    t60 = math.tan(math.pi / 3)
    xf = -R - SHELL_KEY_OUT                   # площина площадки: зазор до спинки 0.3 - SHELL_KEY_OUT
    wk = (SHELL_KEY + SHELL_KEY_OUT) * t60 / (t60 - 1)   # де скіс 45° (друк без підтримок) виходить на стінку
    h = h.union(prism([(xf, -SHELL_L / 2, 0), (xf, -SHELL_L / 2, SHELL_KEY), (-R + wk / t60 + 0.6, -SHELL_L / 2, wk + 0.6), (-R + 0.8, -SHELL_L / 2, 0)], (0, SHELL_L, 0)))
    return h


def place_shell(shell, s, top):
    """Половинка ковпачка на своєму місці в збірці (s=±1 — бік, top — верхня чи нижня)."""
    p = shell if top else shell.rotate((0, 0, 0), (1, 0, 0), 180)
    if s < 0:
        p = p.rotate((0, 0, 0), (0, 0, 1), 180)
    return p.translate((s * (A / 2 + SHELL_OFF), B + C / 2, ZW))


def make_clamp():
    """Хомутовий вузол на щоглу Ø25–50. V зверху (вздовж X) — вертикальна поляризація,
    V на торці (вздовж Z) — горизонтальна."""
    hgt, y0, y1 = 30.0, -TAB / 2, TAB / 2 + 15
    b = W(box(-TAB / 2, TAB / 2, y0, y1, 0, hgt))
    cuts = [prism([(-TAB / 2 - 1, -10, hgt + .01), (-TAB / 2 - 1, 10, hgt + .01), (-TAB / 2 - 1, 0, hgt - 10)], (TAB + 2, 0, 0)),
            prism([(-10, y1 + .01, -1), (10, y1 + .01, -1), (0, y1 - 10, -1)], (0, 0, hgt + 2)),
            box(-6.5, 6.5, y0 - 1, y1 + 1, 8, 11.5),               # стрічка хомута для V зверху
            box(-TAB / 2 - 1, TAB / 2 + 1, y1 - 18, y1 - 14.5, 8.5, 21.5)]  # для V на торці
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * HOLE_PITCH / 2, sy * HOLE_PITCH / 2
            cuts.append(cyl((x, y, -1), (0, 0, 1), M4 / 2, hgt + 2))
            r = 7.3 / 2 / math.cos(math.pi / 6)
            cuts.append(prism([(x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a)), hgt - 9)
                               for a in range(0, 360, 60)], (0, 0, 10)))
    for c in cuts:
        b = b.cut(c)
    return b


WB_T = 8.0          # товщина пластин настінного кронштейна
WB_H = 64.0         # ширина кронштейна (вздовж елементів антени)
WB_WALL = 80.0      # довжина настінної пластини
WB_D = 36.0         # від настінної пластини до центру кріпильної площадки рами
WB_TILT = 20.0      # діапазон повороту рами в дугових пазах, ±градусів
WB_SCREW = 5.2      # отвір під шуруп 4,5–5 мм


def make_wall_bracket():
    """Г-подібний кронштейн на плоску стіну. Стіна — площина x=0, полиця виступає вздовж +X.
    Рама прикручується площадкою до грані полиці (y=+WB_T/2), антена дивиться від стіни.
    Модель у положенні для друку (профіль «Г» лежить на столі)."""
    cx, cz, t = WB_T + WB_D, WB_H / 2, WB_T
    arm_len = cx + TAB / 2 + 3
    b = W(box(0, t, -WB_WALL / 2, WB_WALL / 2, 0, WB_H))
    b = b.union(box(t - 0.1, arm_len, -t / 2, t / 2, 0, WB_H))
    b = b.union(prism([(t, -t / 2, 0), (t, -WB_WALL / 2 + 6, 0), (arm_len - 12, -t / 2, 0)], (0, 0, 5)))   # косинка
    b = b.union(prism([(t, t / 2, 0), (t, t / 2 + 8, 0), (t + 8, t / 2, 0)], (0, 0, WB_H)))                 # галтель
    cuts = []
    # дугові пази під 4 гвинти M4 площадки
    rr = HOLE_PITCH / 2 * math.sqrt(2)
    for a0 in (45, 135, 225, 315):
        angs = [math.radians(a0 + d) for d in range(int(-WB_TILT), int(WB_TILT) + 1, 2)]
        outer = [(cx + (rr + M4 / 2) * math.cos(a), -t, cz + (rr + M4 / 2) * math.sin(a)) for a in angs]
        inner = [(cx + (rr - M4 / 2) * math.cos(a), -t, cz + (rr - M4 / 2) * math.sin(a)) for a in reversed(angs)]
        cuts.append(prism(outer + inner, (0, 2 * t, 0)))
        for a in (angs[0], angs[-1]):
            cuts.append(cyl((cx + rr * math.cos(a), -t, cz + rr * math.sin(a)), (0, 1, 0), M4 / 2, 2 * t))
    # отвори під шурупи з потаєм
    for y in (-WB_WALL / 2 + 12, WB_WALL / 2 - 12):
        for z in (12, WB_H - 12):
            cuts.append(cyl((-1, y, z), (1, 0, 0), WB_SCREW / 2, t + 2))
            cuts.append(cq.Solid.makeCone(WB_SCREW / 2, 5.2, 2.6, cq.Vector(t - 2.6, y, z), cq.Vector(1, 0, 0)))
    for c in cuts:
        b = b.cut(c)
    return b


def make_wires():
    r = WD / 2
    segs = []
    for s in (-1, 1):
        segs.append(cyl((s * FEED_GAP / 2, 0, ZW), (s, 0, 0), r, A / 2 - FEED_GAP / 2))
        segs.append(cyl((s * A / 2, 0, ZW), (0, 1, 0), r, B))
        segs.append(cyl((s * A / 2, E, ZW), (0, -1, 0), r, D))
    segs.append(cyl((-A / 2, E, ZW), (1, 0, 0), r, A))
    w = W(segs[0])
    for s in segs[1:]:
        w = w.union(s)
    return w


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    frame, lid, cap, clamp, wires, jig = make_frame(), make_lid(), make_tip_cap(), make_clamp(), make_wires(), make_jig()
    shell = make_tip_shell()
    shell_print = shell.rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, SHELL_R * math.cos(math.pi / 6)))

    # найкращий кут повороту рами на столі
    best = None
    for ang in [a / 2 for a in range(0, 181)]:
        bb = frame.rotate((0, 0, 0), (0, 0, 1), ang).val().BoundingBox()
        m = max(bb.xlen, bb.ylen)
        if best is None or m < best[0]:
            best = (m, ang, bb.xlen, bb.ylen)
    print(f"A={A:.1f} B={B:.1f} C={C:.1f} D={D:.1f} E={E:.1f}")
    bb = frame.val().BoundingBox()
    print(f"рама: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} мм; поворот {best[1]}° -> {best[2]:.1f} x {best[3]:.1f} (стіл {BED})")
    frame_print = frame.rotate((0, 0, 0), (0, 0, 1), best[1])

    parts = {"moxon_frame_print": frame_print, "moxon_feedbox_lid": lid, "moxon_wire_cap_x4": cap, "moxon_gap_jig": jig, "moxon_tip_shell_x4": shell_print, "moxon_mast_clamp": clamp, "moxon_wall_bracket": make_wall_bracket()}
    for n, p in parts.items():
        s = p.val()
        print(f"  {n}: valid={s.isValid()} solids={len(p.solids().vals())} V={s.Volume() / 1000:.1f} см3")
        cq.exporters.export(p, f"{OUT}/{n}.stl", tolerance=0.01, angularTolerance=0.1)

    asm = cq.Assembly()
    asm.add(frame, name="frame", color=cq.Color(0.2, 0.2, 0.22))
    asm.add(wires, name="wire", color=cq.Color(0.85, 0.5, 0.2))
    ring = W(cyl((0, RING_Y, BOX_FLOOR + 2.6), (0, 0, 1), RING_OD / 2, RING_H)).cut(cyl((0, RING_Y, 0), (0, 0, 1), RING_ID / 2, 30))
    asm.add(ring, name="ferrite_FT-50A-61", color=cq.Color(0.35, 0.45, 0.55))
    asm.add(lid.rotate((0, 0, 0), (0, 1, 0), 180).translate((0, 0, BOX_H + 2 + 12)), name="lid", color=cq.Color(0.5, 0.5, 0.55))
    for s in (-1, 1):
        for k, y in enumerate((B - TIP_AIR - FING_L, B + C + TIP_AIR)):
            c = cap if s < 0 else cap.mirror("YZ")
            asm.add(c.rotate((0, 0, 0), (0, 1, 0), 180).translate((s * A / 2, y, H + 2.4 + 12)), name=f"cap{s}{k}", color=cq.Color(0.5, 0.5, 0.55))
    for s in (-1, 1):
        for top in (True, False):
            p = place_shell(shell, s, top)
            vf = p.intersect(frame).val().Volume() if p.intersect(frame).vals() else 0
            vw = p.intersect(wires).val().Volume() if p.intersect(wires).vals() else 0
            print(f"  ковпачок s={s} top={top}: перетин з рамою {vf:.2f} мм3, з дротом {vw:.2f} мм3")
            asm.add(p, name=f"shell{s}{int(top)}", color=cq.Color(0.8, 0.8, 0.85, 0.6))
    asm.add(clamp.rotate((0, 0, 0), (1, 0, 0), 180).translate((0, E + TAIL, -6)), name="clamp", color=cq.Color(0.35, 0.35, 0.4))
    asm.save(f"{OUT}/moxon_assembly.step")

    r = 3.0  # радіус згину по осі дроту
    k = 2 * r - math.pi * r / 2
    print(f"дріт: вібратор 2 x {A / 2 - FEED_GAP / 2 + B - k:.1f} мм, рефлектор {A + 2 * D - 2 * k:.1f} мм (радіус згину {r} мм)")
