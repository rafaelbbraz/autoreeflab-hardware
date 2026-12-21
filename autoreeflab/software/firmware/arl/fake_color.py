# fake_color.py — the color chemistry of the FAKE HAL (PC only, never on the Pico): what the AS7341 of each cell sees.
# Mirror of calc/src/chem.rs (same numbers, all ESTIMATED from the literature, no bench yet):
#  - counts = BASE (white LED through the empty 22 mm vial) · 10^(−A(λ)) per channel, A(λ) = sum of Gaussian bands;
#  - cell c: when every reagent of a method is in the cell, its colored product forms with extent 1 − exp(−t/τ)
#    since the last of them; the product's absorbance follows the analyte concentration in the cell (Beer–Lambert);
#  - cell t: EDTA titration with a metallochromic indicator: free metal from M + Y ⇌ MY (K'MY), bound indicator
#    fraction from M + In ⇌ MIn (K'MIn); bound = wine red (band ~550 nm), free = blue (~620 nm).
import math

NM = {"f1": 415, "f2": 445, "f3": 480, "f4": 515, "f5": 555, "f6": 590, "f7": 630, "f8": 680, "clear": None, "nir": 910}
BASE = {"f1": 812, "f2": 2301, "f3": 4410, "f4": 6120, "f5": 8034, "f6": 9850, "f7": 12011, "f8": 18342,
        "clear": 30210, "nir": 1530}
DARK = 3                        # counts with the LED off
SAMPLE_BACKGROUND = 0.003       # flat absorbance of reef water (ESTIMATED)

# method: reagent channels that make the color, band (peak nm, sigma nm), absorbance at the peak per unit of the
# analyte IN THE CELL (ppm of the cell = ppm of the sample × sample fraction), reagent blank, τ (s).
# k_cell = chem.rs a_per_unit / the protocol's nominal sample fraction.
COLOR = {
    "po4": {"needs": (16, 17), "band": (880, 160), "k_cell": 0.63 / (10.0 / 10.52), "blank": 0.010, "tau_s": 150},
    "no3": {"needs": (18, 19, 20), "band": (540, 45), "k_cell": 0.05 / (1.0 / 10.9), "blank": 0.020, "tau_s": 120},
    "si": {"needs": (25, 26, 27, 28), "band": (810, 150), "k_cell": 0.51 / (10.0 / 11.2), "blank": 0.015, "tau_s": 60},
    "k": {"needs": (21, 22, 23), "band": (630, 1000), "k_cell": 0.001 / (0.5 / 10.9), "blank": 0.010, "tau_s": 30},
    "iodine": {"needs": (24,), "band": (590, 40), "k_cell": 1.67 / (10.0 / 10.3), "blank": 0.030, "tau_s": 60},
}
WATER = {"po4": 0.06, "no3": 8.0, "si": 0.3, "k": 400.0, "iodine": 0.06, "ca": 420.0, "mg": 1300.0}   # ppm, the "sump"
# ARL-P1, the mixed standard in RO on channel 30 (mg/kg; STANDARDS_PROPOSAL.md §1.3; iodine as iodate, PENDING): no
# salt, no alkalinity, only the 5 analytes of the color methods
STANDARD = {"po4": 2.00, "no3": 10.0, "si": 10.0, "k": 125.0, "iodine": 0.60}
# a reagent counts as present (its color and its reagent blank) above 1 mg in the cell: what the rinses leave of the
# previous point of a curve (~10⁻⁸ kg) does not color the next one
REAGENT_MIN_KG = 1e-6
M_CA, M_MG = 40.078, 24.305

# titration (cell t): indicator channel → method. a0 = indicator absorbance per (g indicator / g cell): 1.0 g of Ca 1
# in ~9 g and 0.3 g of Mg B in ~7.6 g both give ~0.8 at the band peak.
TITRATION = {
    7: {"metals": ("ca",), "log_k_my": 10.7, "log_k_min": 5.0, "bound": (555, 50), "free": (625, 50), "a0": 7.2},
    10: {"metals": ("ca", "mg"), "log_k_my": 8.3, "log_k_min": 5.4, "bound": (540, 50), "free": (615, 50), "a0": 20.3},
}
EDTA = {8: 0.05, 11: 0.1}       # titrant channel → mol/kg (Ca 2, Mg TIT)


def band(peak_nm, sigma_nm, nm):
    return math.exp(-(nm - peak_nm) ** 2 / (2.0 * sigma_nm ** 2))


def counts(bands, flat):
    """bands: [((peak, sigma), a_peak)] → {channel: counts before noise}"""
    out = {}
    for k, nm in NM.items():
        if nm is not None:
            a = flat + sum(ap * band(b[0], b[1], nm) for b, ap in bands)
            out[k] = BASE[k] * 10 ** (-a)
    out["clear"] = BASE["clear"] * sum(out[k] / BASE[k] for k in NM if k.startswith("f")) / 8
    return out


def free_metal(mt, yt, k):
    """free metal (mol/L): positive root of k·M² + (1 − k(mt − yt))·M − mt = 0, without cancellation"""
    b = 1.0 - k * (mt - yt)
    disc = math.sqrt(b * b + 4.0 * k * mt)
    return (-b + disc) / (2.0 * k) if b < 0 else 2.0 * mt / (b + disc)


def color_bands(cell, extent_of):
    """cell c: the bands of every method whose reagents are all in the cell"""
    out = []
    kg = cell["kg"]
    for name, m in COLOR.items():
        if all(cell["reag"].get(ch, 0) > REAGENT_MIN_KG for ch in m["needs"]):
            conc = cell["an"].get(name, 0.0) / kg
            out.append((m["band"], m["k_cell"] * conc * extent_of(name, m) + m["blank"]))
    return out


def titration_bands(cell, density):
    """cell t: indicator in its bound/free forms, if an indicator is in the cell"""
    kg = cell["kg"]
    for ch, m in TITRATION.items():
        ind = cell["reag"].get(ch, 0.0)
        if ind <= 0:
            continue
        v_l = kg / density
        mt = sum(cell["an"].get(x, 0.0) / density / 1000.0 / {"ca": M_CA, "mg": M_MG}[x] for x in m["metals"]) / v_l
        yt = cell["edta"] / v_l
        mf = free_metal(mt, yt, 10 ** m["log_k_my"])
        x = 10 ** m["log_k_min"] * mf
        f = x / (1 + x)
        a = m["a0"] * ind / kg
        return [(m["bound"], a * f), (m["free"], a * (1 - f))]
    return []
