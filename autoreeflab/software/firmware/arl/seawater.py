# seawater.py — seawater carbonate chemistry (total scale, mol/kg-solution), a port of calc/src/seawater.rs (same
# formulas, same sources). Used by the fake HAL so a titration on the PC gives a realistic pH curve. Pure math: it
# would run on the Pico too, but only hal_fake.py imports it.
import math


def t_k(c):
    return c + 273.15


def ph_tris(s, tc):
    """pH of the Tris buffer (0.04 mol/kg) in synthetic seawater. DelValls & Dickson (1998), Deep-Sea Res. I 45."""
    t = t_k(tc)
    return ((11911.08 - 18.2499 * s - 0.039336 * s * s) / t - 366.27059 + 0.53993607 * s + 0.00016329 * s * s
            + (64.52243 - 0.084041 * s) * math.log(t) - 0.11149858 * t)


def nernst(tc):
    """Nernst slope (mV per pH unit)"""
    return 8.314462618 * t_k(tc) * math.log(10) / 96485.33212 * 1000.0


def k1(s, tc):
    """carbonate K1. Lueker, Dickson & Keeling (2000), Mar. Chem. 70"""
    t = t_k(tc)
    return 10 ** -(3633.86 / t - 61.2172 + 9.67770 * math.log(t) - 0.011555 * s + 0.0001152 * s * s)


def k2(s, tc):
    t = t_k(tc)
    return 10 ** -(471.78 / t + 25.9290 - 3.16967 * math.log(t) - 0.01781 * s + 0.0001122 * s * s)


def kb(s, tc):
    """borate KB. Dickson (1990), Deep-Sea Res. 37"""
    t, r = t_k(tc), math.sqrt(s)
    return math.exp((-8966.90 - 2890.53 * r - 77.942 * s + 1.728 * s * r - 0.0996 * s * s) / t + 148.0248
                    + 137.1942 * r + 1.62142 * s - (24.4344 + 25.085 * r + 0.2474 * s) * math.log(t) + 0.053105 * r * t)


def kw(s, tc):
    """Kw. Millero (1995), Geochim. Cosmochim. Acta 59"""
    t = t_k(tc)
    return math.exp(148.9652 - 13847.26 / t - 23.6521 * math.log(t)
                    + (118.67 / t - 5.977 + 1.0495 * math.log(t)) * math.sqrt(s) - 0.01615 * s)


def bt(s):
    """total boron (mol/kg). Uppström (1974)"""
    return 0.000416 * s / 35.0


def density(s):
    return 0.99705 + 0.000757 * s


def dkh(ta_mol_kg, s):
    return ta_mol_kg * 1000.0 * density(s) * 2.8


def ta(h, dic, btot, s, tc):
    """total alkalinity (mol/kg): carbonate + borate + water"""
    a1, a2, b, w = k1(s, tc), k2(s, tc), kb(s, tc), kw(s, tc)
    return dic * (a1 * h + 2.0 * a1 * a2) / (h * h + a1 * h + a1 * a2) + btot * b / (b + h) + w / h - h


def solve_ph(f):
    """pH that zeroes f(h) (increasing in pH), bisection between pH 1 and 13"""
    lo, hi = 1.0, 13.0
    for _ in range(60):
        m = 0.5 * (lo + hi)
        if f(10 ** -m) > 0.0:
            hi = m
        else:
            lo = m
    return 0.5 * (lo + hi)


def dic_from(ta_, ph, s, tc):
    """DIC (mol/kg) of a water with alkalinity ta_ and the given pH"""
    h = 10 ** -ph
    a1, a2, b, w = k1(s, tc), k2(s, tc), kb(s, tc), kw(s, tc)
    return (ta_ - bt(s) * b / (b + h) - w / h + h) * (h * h + a1 * h + a1 * a2) / (a1 * h + 2.0 * a1 * a2)


def ph_of(ta_, dic, btot, s, tc):
    """pH of a closed solution with this alkalinity, DIC and boron"""
    return solve_ph(lambda h: ta(h, dic, btot, s, tc) - ta_)


def ph_after_acid(ta_, dic, m_s, c, m_a, s, tc):
    """pH after m_a g of acid c mol/kg in m_s g of sample (closed system, no CO2 loss)"""
    m = m_s + m_a
    return ph_of((ta_ * m_s - c * m_a) / m, dic * m_s / m, bt(s) * m_s / m, s, tc)
