"""Checks for the materials, the ray tracing and a small reconstruction."""
import sys
from pathlib import Path

import numpy as np
import pytest
import spekpy

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cbct import materials, scan
from cbct.phantom import Cylinder, Phantom, insert_phantom


def test_water_matches_nist_table():
    assert materials.mu("water", 60) == pytest.approx(0.02059)          # 1/mm


@pytest.mark.parametrize("ours, theirs", [("water", "Water, Liquid"), ("fat", "Adipose Tissue (ICRU)"),
                                          ("bone", "Bone, Cortical (ICRU)"), ("lung", "Lung Inflated (ICRU)")])
def test_nist_values_agree_with_spekpy(ours, theirs):
    """Guards against a typing mistake: SpekPy carries its own attenuation data."""
    s = spekpy.Spek(kvp=125, th=14, dk=1.0)
    k, before = s.get_spectrum()
    s.filter(theirs, 10)                                                # 10 mm of the material
    k, after = s.get_spectrum()
    ok = after > 0
    theirs_mu = -np.log(after[ok] / before[ok]) / 10
    for e in (30, 40, 60, 80, 100):
        value = np.exp(np.interp(np.log(e), np.log(k[ok]), np.log(theirs_mu)))
        assert value == pytest.approx(materials.mu(ours, e), rel=0.01)


def test_hu_scale():
    w = materials.mu("water", 60)
    assert materials.to_hu(w, w) == 0 and materials.to_hu(0.0, w) == -1000


def test_central_ray_crosses_full_diameter():
    c = Cylinder("water", 100.0)
    L = c.chord(np.array([0, 0, 1000.0]), np.array([[0, 0, -500.0], [300.0, 0, -500.0]]))
    assert L == pytest.approx([200.0, 0.0])


def test_path_lengths_match_brute_force():
    """Step along random rays in tiny steps and count which material we are in."""
    rng = np.random.default_rng(1)
    ph = insert_phantom(200.0)
    src = np.array([0.0, 0.0, 1000.0])
    pts = np.c_[rng.uniform(-150, 150, 30), rng.uniform(-250, 250, 30), np.full(30, -500.0)]
    got = ph.path_lengths(src, pts)
    t = (np.arange(60000) + 0.5) / 60000
    for i, p in enumerate(pts):
        pos = src + t[:, None] * (p - src)
        step = np.linalg.norm(p - src) / 60000
        ins = [((pos[:, 0] - c.x) ** 2 + (pos[:, 2] - c.z) ** 2 < c.radius**2) & (abs(pos[:, 1]) < c.half_height)
               for c in ph.inserts]
        body = (pos[:, 0] ** 2 + pos[:, 2] ** 2 < 100.0**2) & (abs(pos[:, 1]) < 120.0)
        for c, m in zip(ph.inserts, ins):
            assert got[c.material][i] == pytest.approx(m.sum() * step, abs=0.2)
        assert got["water"][i] == pytest.approx((body & ~np.any(ins, axis=0)).sum() * step, abs=0.2)


def test_small_scan_recovers_water():
    geo = scan.make_geometry(120)
    p = scan.project_mono(Phantom(Cylinder("water", 80.0)), geo, 60, pixel=2.0)
    rec = scan.fdk(p, geo, pixel=2.0, voxel=4.0, n_xz=64, n_y=5)
    w = materials.mu("water", 60)
    assert abs(materials.to_hu(rec[24:40, 2, 24:40].mean(), w)) < 10
