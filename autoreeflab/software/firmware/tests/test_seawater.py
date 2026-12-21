"""Step 11: the fake HAL chemistry — the seawater carbonate model ported from calc/src/seawater.rs (same checks as the
Rust tests) — and a full KH run on the PC giving a realistic titration curve."""
import math

from arl import seawater as W
from arl import startup
from arl.hal_fake import HalFake


def near(a, b, tol):
    assert abs(a - b) < tol, (a, b, tol)


def test_constants_match_the_rust_tests():                  # Dickson et al. (2007), Guide to best practices, ch. 5
    near(-math.log10(W.k1(35, 25)), 5.8472, 0.002)
    near(-math.log10(W.k2(35, 25)), 8.9660, 0.002)
    near(-math.log10(W.kb(35, 25)), 8.5975, 0.002)
    near(math.log(W.kw(35, 25)), -30.434, 0.01)
    near(W.nernst(25), 59.16, 0.01)
    near(W.ph_tris(35, 25), 8.0936, 0.002)
    near(W.dkh(0.0023, 35), 6.59, 0.01)


def test_dic_round_trip_and_excess_acid():
    d = W.dic_from(0.0023, 8.1, 35, 25)
    assert 0.0018 < d < 0.0022
    near(W.ph_after_acid(0.0023, d, 20, 0.1, 0, 35, 25), 8.1, 1e-6)
    near(W.ph_after_acid(0.0023, d, 20, 0.1, 0.0023 * 20 / 0.1 + 0.15, 35, 25), 3.14, 0.05)


def _tower():
    cfg = startup.config("tower")
    cfg.SETTLE_MS = 150
    return HalFake(cfg, seed=3)


def test_fake_cell_follows_the_model_while_acid_goes_in():
    h = _tower()
    h.add_sample("t", 0.0082)
    near(h.ph_real("t"), h.sample_ph, 1e-3)
    mv = h.ph_mV("t")
    near(mv, 400 - W.nernst(25) * h.sample_ph, 0.5)            # E0 400 mV, Nernst slope, small noise
    h.add_acid("t", 0.0005, 0.02)
    expected = W.ph_after_acid(h.sample_ta, W.dic_from(h.sample_ta, h.sample_ph, 35, 25), 8.2, 0.02, 0.5, 35, 25)
    near(h.ph_real("t"), expected, 1e-4)


def test_noise_is_small_and_repeatable_with_the_seed():
    a, b = _tower(), _tower()
    for h in (a, b):
        h.add_sample("t", 0.0082)
    ra = [a.ph_mV("t") for _ in range(20)]
    rb = [b.ph_mV("t") for _ in range(20)]
    assert ra == rb and max(ra) - min(ra) < 1.5 and len(set(ra)) > 1


def test_full_kh_run_gives_a_realistic_titration_curve(tmp_path):
    from test_executor import Tower, KH
    t = Tower(tmp_path)
    t.ex.start(KH)
    assert t.ex.run() == "completed"
    reads = [e for e in t.events() if e["type"] == "reading" and e["body"].get("step") == "titrate.2"]
    doses = [e for e in t.events() if e["type"] == "dose" and e["body"]["channel"] == 6]
    sample = next(e for e in t.events() if e["type"] == "dose" and e["body"]["step"] == "sample")["body"]["mass_g"]
    mv = [e["body"]["data"]["ph_mV"] for e in reads]
    acid = [sum(d["body"]["mass_g"] for d in doses[:i + 1]) for i in range(len(reads))]
    from arl.hal_fake import HCL_KH_TIT as C
    h = t.hal
    ph0 = W.ph_after_acid(h.sample_ta, W.dic_from(h.sample_ta, h.sample_ph, 35, 25), sample, C, acid[0], 35, 25)
    near(mv[0], 400 - 59.16 * ph0, 3)                          # the 1st read already has the 1st acid dose in
    assert all(b >= a - 1.0 for a, b in zip(mv, mv[1:]))        # mV only goes up (pH down), apart from the noise
    jumps = [(mv[i + 1] - mv[i]) / (acid[i + 1] - acid[i]) for i in range(len(mv) - 1)]
    eq = acid[jumps.index(max(jumps))]                          # steepest point ≈ equivalence
    expected = t.hal.sample_ta * sample / C                     # g of titrant that neutralise the sample
    assert abs(eq - expected) / expected < 0.08, (eq, expected)
    assert mv[-1] - mv[0] >= 250 and 400 - 59.16 * 3.6 - 10 < mv[-1] < 400 - 59.16 * 2.5
