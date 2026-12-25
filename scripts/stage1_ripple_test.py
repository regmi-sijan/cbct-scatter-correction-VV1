"""Stage 1 extra: what causes the ripples in a noise-free reconstruction?

Same 20 cm phantom, scanned and reconstructed with different settings. We report
the voxel-to-voxel spread (standard deviation) in each region. With no noise in
the data, any spread is an artifact. Takes about 3 minutes on 2 CPU cores.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from cbct import phantom, scan
from stage1_reconstruction import measure

ENERGY = 60.0

if __name__ == "__main__":
    ph = phantom.insert_phantom(200.0)
    cases = []
    for views, rays in ((360, 1), (720, 1), (720, 3)):
        geo = scan.make_geometry(views)
        p = scan.project_mono(ph, geo, ENERGY, 1.0, rays)
        for hann in (0.0, 1.0):
            rows = measure(scan.fdk(p, geo, hann=hann), ph, ENERGY)
            cases.append(dict(views=views, rays_across_pixel=rays, hann=hann,
                              largest_spread_HU=max(r["sd_HU"] for r in rows),
                              worst_error_HU=max(abs(r["error_HU"]) for r in rows),
                              spread_HU={r["region"]: r["sd_HU"] for r in rows}))
            c = cases[-1]
            print(f"{views} views, {rays} ray(s) per pixel, Hann {hann:.0f}: "
                  f"largest spread {c['largest_spread_HU']:.1f} HU, worst mean error {c['worst_error_HU']:.2f} HU", flush=True)
    out = dict(note="SIMULATED. No scatter, no noise, 60 keV, 20 cm phantom.", cases=cases)
    (ROOT / "results" / "stage1_ripple_test.json").write_text(json.dumps(out, indent=2))
