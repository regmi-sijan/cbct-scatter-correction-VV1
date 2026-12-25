"""Stage 1: scan a known phantom without scatter, reconstruct it, compare.

Pass mark (our choice): every insert within 10 HU of its input value.
Everything here is simulated.
"""
import argparse, json, sys, time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from cbct import materials, phantom, scan

PASS_HU = 10.0


def measure(rec, ph, energy, voxel=1.0):
    """Mean and spread in the inner 80% of each insert, central 11 slices (11 mm)."""
    nz, ny, nx = rec.shape
    x = scan.voxel_axis(nx, voxel)
    zz, xx = np.meshgrid(x, x, indexing="ij")
    slab = rec[:, ny // 2 - 5: ny // 2 + 6, :]
    mu_w = materials.mu("water", energy)
    R = ph.body.radius
    spots = [(c.material, c.material, c.x, c.z, 0.8 * c.radius) for c in ph.inserts]
    spots += [("water, centre", "water", 0.0, 0.0, 12.0),
              ("water, edge", "water", 0.82 * R * np.cos(np.radians(30)), 0.82 * R * np.sin(np.radians(30)), 10.0)]
    rows = []
    for name, mat, cx, cz, r in spots:
        mask = (xx - cx) ** 2 + (zz - cz) ** 2 <= r**2
        vals = slab.transpose(1, 0, 2)[:, mask]
        true, got = materials.mu(mat, energy), float(vals.mean())
        rows.append(dict(region=name, true_mu_per_cm=10 * true, recon_mu_per_cm=10 * got,
                         true_HU=materials.to_hu(true, mu_w), recon_HU=materials.to_hu(got, mu_w),
                         error_HU=1000 * (got - true) / mu_w, sd_HU=1000 * float(vals.std()) / mu_w,
                         voxels=int(vals.size)))
    return rows


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--diameter", type=float, default=200.0, help="water cylinder, mm")
    ap.add_argument("--energy", type=float, default=60.0, help="keV")
    ap.add_argument("--views", type=int, default=720)
    ap.add_argument("--pixel", type=float, default=1.0, help="mm")
    ap.add_argument("--rays", type=int, default=3, help="rays averaged across one pixel")
    ap.add_argument("--hann", type=float, default=1.0, help="0 = plain ramp filter")
    a = ap.parse_args()

    ph = phantom.insert_phantom(a.diameter)
    geo = scan.make_geometry(a.views)
    t0 = time.time(); p = scan.project_mono(ph, geo, a.energy, a.pixel, a.rays)
    t1 = time.time(); rec = scan.fdk(p, geo, a.pixel, hann=a.hann)
    t2 = time.time()
    rows = measure(rec, ph, a.energy)
    worst = max(abs(r["error_HU"]) for r in rows)
    out = dict(note="SIMULATED. No scatter, no noise, one photon energy.",
               diameter_mm=a.diameter, energy_keV=a.energy, views=a.views, pixel_mm=a.pixel, voxel_mm=1.0,
               rays_across_pixel=a.rays, hann=a.hann,
               project_s=t1 - t0, fdk_s=t2 - t1, pass_mark_HU=PASS_HU, worst_error_HU=worst,
               passed=bool(worst <= PASS_HU), regions=rows)
    tag = f"stage1_d{a.diameter / 10:.0f}cm"
    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / "results" / f"{tag}.json").write_text(json.dumps(out, indent=2))
    np.savez_compressed(ROOT / "results" / f"{tag}_slice.npz", mid=rec[:, rec.shape[1] // 2, :], view0=p[0])
    for r in rows:
        print(f"{r['region']:14s} true {r['true_mu_per_cm']:.4f}  recon {r['recon_mu_per_cm']:.4f} /cm"
              f"   true {r['true_HU']:8.1f}  recon {r['recon_HU']:8.1f} HU   error {r['error_HU']:+.2f} HU  sd {r['sd_HU']:.2f}")
    print(f"worst error {worst:.2f} HU -> {'PASS' if out['passed'] else 'FAIL'}   "
          f"(projections {t1 - t0:.0f} s, FDK {t2 - t1:.0f} s)")
