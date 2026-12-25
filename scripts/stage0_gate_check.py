"""Stage 0 tool check: a small GATE 10 cone-beam run on a water cylinder.

It answers two questions only:
  1. Does GATE separate unscattered (primary) and scattered photons for us?
  2. How many photons per second can this computer track?
The scatter numbers it prints are a sanity check, not project results.
"""
import argparse, json, time
from pathlib import Path

import numpy as np
import opengate as gate
import SimpleITK as sitk
import spekpy

mm, cm, m, keV = (gate.g4_units[u] for u in ("mm", "cm", "m", "keV"))

SAD, SDD = 1000.0, 1500.0          # mm, source to axis / source to detector
PANEL = (400.0, 300.0)             # mm, transverse (x) by axial (y)


def spectrum(kvp):
    """Tungsten-anode spectrum from SpekPy, 2.7 mm Al filter (stand-in values)."""
    s = spekpy.Spek(kvp=kvp, th=14, dk=1.0)
    s.filter("Al", 2.7)
    k, phi = s.get_spectrum()                      # k = bin centres, 1 keV wide
    return np.append(k - 0.5, k[-1] + 0.5), phi, s.get_emean()


def run(n, threads, diameter_mm, kvp, pixel_mm, out, seed):
    sim = gate.Simulation()
    sim.output_dir = Path(out)
    sim.number_of_threads = threads
    sim.random_seed = seed
    sim.progress_bar = False
    sim.world.size = [1 * m, 1 * m, 3.4 * m]
    sim.world.material = "G4_AIR"

    if diameter_mm > 0:
        cyl = sim.add_volume("Tubs", "phantom")
        cyl.rmin, cyl.rmax, cyl.dz = 0, diameter_mm / 2 * mm, 120 * mm
        cyl.material = "G4_WATER"
        # cylinder axis (local z) turned onto the rotation axis (y)
        cyl.rotation = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)

    plane = sim.add_volume("Box", "detector")
    plane.size = [PANEL[0] * mm, PANEL[1] * mm, 1 * mm]
    plane.translation = [0, 0, (SDD - SAD) * mm]
    plane.material = "G4_AIR"

    # G4EmLivermore: detailed low-energy photon physics (Compton, Rayleigh, photo)
    sim.physics_manager.physics_list_name = "G4EmLivermorePhysics"
    sim.physics_manager.global_production_cuts.all = 1 * m   # do not track electrons

    src = sim.add_source("GenericSource", "tube")
    src.particle = "gamma"
    edges, weights, emean = spectrum(kvp)
    src.energy.type = "spectrum_histogram"
    src.energy.spectrum_energy_bin_edges = edges * keV
    src.energy.spectrum_weights = weights
    # Rays start on a small box 60 mm behind the focal spot, pass through the
    # focal spot, then open to cover exactly the panel.
    back = 60.0
    src.position.type = "box"
    src.position.size = [PANEL[0] * back / SDD * mm, PANEL[1] * back / SDD * mm, 1e-3 * mm]
    src.position.translation = [0, 0, -(SAD + back) * mm]
    src.direction.type = "focused"
    src.direction.focus_point = [0, 0, -SAD * mm]
    src.number_of_primaries = int(n)      # TOTAL over all threads in opengate 10.1.2

    act = sim.add_actor("FluenceActor", "fluence")
    act.attached_to = "detector"
    act.output_filename = "fluence.mhd"
    act.spacing = [pixel_mm * mm, pixel_mm * mm, 1 * mm]
    act.size = [int(PANEL[0] / pixel_mm), int(PANEL[1] / pixel_mm), 1]
    act.score_by_process = True
    names = [q + p for q in ("counts", "energy")
             for p in ("", "_primaries", "_compton", "_rayleigh", "_secondaries")]
    for name in names:
        getattr(act, name).active = True

    stats = sim.add_actor("SimulationStatisticsActor", "stats")
    t0 = time.time()
    sim.run()          # one simulation per Python process (a GEANT4 limit)
    wall = time.time() - t0
    img = {k: np.squeeze(sitk.GetArrayFromImage(sitk.ReadImage(str(getattr(act, k).get_output_path()))))
           for k in names}
    return img, wall, float(stats.counts.duration) / 1e9, emean


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=float, default=1e6)
    ap.add_argument("--threads", type=int, default=1)
    ap.add_argument("--diameter", type=float, default=200.0, help="mm; 0 = open field")
    ap.add_argument("--kvp", type=float, default=120)
    ap.add_argument("--pixel", type=float, default=10.0)
    ap.add_argument("--out", default="/tmp/stage0")
    ap.add_argument("--seed", type=int, default=20261224)
    a = ap.parse_args()
    img, wall, dur, emean = run(a.n, a.threads, a.diameter, a.kvp, a.pixel, a.out, a.seed)
    ny, nx = img["counts"].shape
    c = (slice(ny // 2 - 2, ny // 2 + 2), slice(nx // 2 - 2, nx // 2 + 2))   # central 4 x 4 cm
    r = {k: float(v[c].sum()) for k, v in img.items()}
    r.update(n=a.n, threads=a.threads, diameter=a.diameter, kvp=a.kvp, emean_keV=float(emean),
             wall_s=wall, sim_s=dur, photons_per_s=a.n / dur,
             total_counts=float(img["counts"].sum()), shape=[ny, nx])
    np.savez_compressed(Path(a.out) / "images.npz", **img)
    print("RESULT " + json.dumps(r))
