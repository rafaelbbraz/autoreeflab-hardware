# fake_fluor.py — the fluorescence of the FAKE HAL (PC only, never on the Pico): what the 2 OPT101 of the fluorometer
# see through the cuvette. Mirror of calc/src/fluor.rs FLUOR_METHODS (same numbers, all ESTIMATED, no bench yet):
#  glow (V) = background + matrix·f_sample + reagent·f_reagent + v_per_unit·(analyte ppm or µg/L in the cuvette)·extent
#  - opa (ammonia, Holmes et al. 1999): the OPA (channel 3) starts the reaction, extent 1 − exp(−t/τ), τ 1800 s × tau_scale;
#  - chl (chlorophyll a in vivo, Welschmeyer 1994): instant; the ruby sphere is the fixed background (0.31 V).
# The ammonium standard (channel 4) brings STANDARD_NH4_PPM.
DARK_V = 0.005                  # OPT101 + ADS1220 with the LED off
OPA_CHANNEL, STANDARD_CHANNEL = 3, 4
STANDARD_NH4_PPM = 1.0          # ammonium standard bottle (ESTIMATED: make it to this strength)
METHODS = {
    "opa": {"analyte": "nh4", "v_per_unit": 6.0, "background": 0.004, "matrix": 0.012, "reagent": 0.03, "tau_s": 1800.0},
    "chl": {"analyte": "chlorophyll", "v_per_unit": 0.06, "background": 0.31, "matrix": 0.004, "reagent": 0.0, "tau_s": 0.0},
}
WATER = {"nh4": 0.03, "chlorophyll": 0.8}       # the "sump": ppm NH4, µg/L chlorophyll a


def glow(channel, kg, sample_kg, reagent_kg, analyte, extent):
    """V of the method's detector with its LED lit (dark not included). analyte = amount·kg (ppm·kg) in the cuvette."""
    m = METHODS[channel]
    if kg <= 1e-12:
        return m["background"]
    return (m["background"] + m["matrix"] * sample_kg / kg + m["reagent"] * reagent_kg / kg
            + m["v_per_unit"] * analyte / kg * extent)
