#!/usr/bin/env python3
"""Moxon rectangle: розміри (регресія Cebik/MoxGen) + перевірка в NEC2 (PyNEC)."""
import math, sys
import numpy as np

C0 = 299.792458  # м*МГц


def moxon(f_mhz, wire_d_mm):
    lam = C0 / f_mhz * 1000.0  # мм
    d1 = math.log10(wire_d_mm / lam)
    A = -0.0008571428571 * d1**2 - 0.009571428571 * d1 + 0.3398571429
    B = -0.002142857143 * d1**2 - 0.02035714286 * d1 + 0.008285714286
    C = 0.001809523381 * d1**2 + 0.01780952381 * d1 + 0.05164285714
    D = 0.001 * d1 + 0.07178571429
    return {k: v * lam for k, v in dict(A=A, B=B, C=C, D=D, E=B + C + D).items()}, lam


def simulate(dim, wire_d_mm, freqs):
    from PyNEC import nec_context
    A, B, C, D, E = (dim[k] / 1000 for k in "ABCDE")
    r = wire_d_mm / 2000
    out = []
    for f in freqs:
        nec = nec_context()
        g = nec.get_geometry()
        nA, nB, nD = 31, 4, 6
        g.wire(1, nA, -A / 2, 0, 0, A / 2, 0, 0, r, 1, 1)        # driven
        g.wire(2, nB, -A / 2, 0, 0, -A / 2, B, 0, r, 1, 1)
        g.wire(3, nB, A / 2, 0, 0, A / 2, B, 0, r, 1, 1)
        g.wire(4, nA, -A / 2, E, 0, A / 2, E, 0, r, 1, 1)        # reflector
        g.wire(5, nD, -A / 2, E, 0, -A / 2, E - D, 0, r, 1, 1)
        g.wire(6, nD, A / 2, E, 0, A / 2, E - D, 0, r, 1, 1)
        nec.geometry_complete(0)
        nec.ld_card(5, 0, 0, 0, 5.8e7, 0, 0)                     # мідь
        nec.ex_card(0, 1, (nA + 1) // 2, 0, 1.0, 0, 0, 0, 0, 0)
        nec.fr_card(0, 1, f, 0)
        # діаграма в площині антени: theta=90, phi 0..359 (phi=270 -> -Y = вперед)
        nec.rp_card(0, 1, 360, 0, 5, 0, 0, 90, 0, 1, 1, 0, 0)
        z = nec.get_input_parameters(0).get_impedance()[0]
        rp = nec.get_radiation_pattern(0)
        gain = np.array(rp.get_gain()).reshape(-1)
        fwd, back = gain[270], gain[90]
        gam = abs((z - 50) / (z + 50))
        out.append((f, z, (1 + gam) / (1 - gam), fwd, fwd - back))
    return out


if __name__ == "__main__":
    f0 = float(sys.argv[1]) if len(sys.argv) > 1 else 433.65
    wd = float(sys.argv[2]) if len(sys.argv) > 2 else 1.78
    dim, lam = moxon(f0, wd)
    print(f"f={f0} МГц  λ={lam:.1f} мм  дріт Ø{wd} мм")
    for k, v in dim.items():
        print(f"  {k} = {v:.1f} мм")
    for f, z, swr, gn, fb in simulate(dim, wd, [f0 - 15, f0 - 10, f0 - 5, f0, f0 + 5, f0 + 10, f0 + 15]):
        print(f"  {f:7.2f} МГц  Z={z.real:5.1f}{z.imag:+6.1f}j  КСХ={swr:4.2f}  G={gn:4.2f} dBi  F/B={fb:5.1f} дБ")
