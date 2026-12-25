# Workflow

## The steps

1. **Phantom.** We describe the object with simple cylinders: water, with bone, fat and lung
   inserts. We know the attenuation of each one from NIST tables.
2. **Primary image.** For each view, straight rays go from the X-ray source to every detector
   pixel. We compute exactly how many millimetres of each material each ray crosses. This gives
   the signal without scatter and without noise.
3. **Scatter image** (planned). GATE, which runs GEANT4, follows millions of photons. It records
   the photons that scattered before they reached the detector.
4. **Measured image** (planned). We add primary and scatter, then add photon noise. This is what
   a real detector would see.
5. **Correction** (planned). Each method estimates the scatter from the measured image and
   subtracts it.
6. **Reconstruction.** RTK turns all views into a 3D image with the FDK method.
7. **Comparison.** We compare with a reference image made from the primary only.

## How the data moves

```mermaid
flowchart TD
    A["cbct/materials.py<br/>NIST attenuation"]:::done --> B["cbct/phantom.py<br/>cylinders and ray lengths"]:::done
    B --> C["cbct/scan.py<br/>geometry, projections, FDK"]:::done
    C --> D["scripts/stage1_reconstruction.py"]:::done
    D --> E["results/stage1_d*cm"]:::done
    E --> F["scripts/stage1_figure.py"]:::done
    F --> H["figures/stage1_reconstruction.png"]:::done
    C --> I["Stages 2 and 3<br/>GATE scatter"]:::todo
    I --> J["Stages 4 and 5<br/>corrections"]:::todo
    J --> K["Stage 6<br/>comparison"]:::todo

    classDef done fill:#1B6CA8,stroke:#0F3F63,color:#FFFFFF
    classDef todo fill:#F2F2F2,stroke:#6B6B6B,color:#111111,stroke-dasharray: 5 4
```

Solid blue boxes work now. Dashed grey boxes are planned.

## Scripts

Run them from the repository folder.

| Script | What it does | Writes | Time on 2 cores |
|---|---|---|---|
| `scripts/stage0_rtk_check.py` | Reconstructs a sphere of known attenuation | prints only | under 1 minute |
| `scripts/stage0_gate_check.py` | Small GATE run on a water cylinder. Options: `--n`, `--threads`, `--diameter`, `--kvp` | images in `--out` | about 1 minute for 20 million photons |
| `scripts/stage1_reconstruction.py` | Stage 1 scan and reconstruction. Option: `--diameter` in mm | `results/stage1_d*cm.json`, `stage1_d*cm_slice.npz` | 1 to 2 minutes |
| `scripts/stage1_ripple_test.py` | Compares six scan and filter settings | `results/stage1_ripple_test.json` | about 3 minutes |
| `scripts/stage1_figure.py` | Draws the Stage 1 figure | `figures/stage1_reconstruction.png` | seconds |

To repeat all of Stage 1:

```bash
for d in 160 200 240; do python scripts/stage1_reconstruction.py --diameter $d; done
python scripts/stage1_ripple_test.py
python scripts/stage1_figure.py
python -m pytest tests
```

## Conventions

- **Axes.** The scanner turns around the y axis. Cylinders stand along y. Room coordinates and
  ray directions come from RTK, so our ray tracing cannot disagree with the reconstruction.
- **Units.** Lengths are in mm. Attenuation is in 1/mm inside the code. In the result files:
  - `stage1_d*cm.json`: attenuation in 1/cm (the names end in `_per_cm`) and in HU.
  - `stage1_d*cm_slice.npz`: `mid`, the middle slice, is in 1/mm. `view0`, the first projection,
    is a line integral and has no unit.
  - `stage0_checks.json`: the RTK attenuation values are in 1/mm.
- **Hounsfield units (HU).** HU = 1000 x (value - water) / water. Water is 0 and vacuum is -1000.
- **Averages.** Region values use the inner 80% of each insert, in the central 11 slices.
- **Reconstruction.** 720 views, 1 mm pixels with three rays averaged across each pixel, 1 mm
  voxels, Hann window.

## GATE notes for anyone who reuses this code

These were found with opengate 10.1.2.

- `number_of_primaries` is the total over all threads, not the number per thread.
- `FluenceActor` with `score_by_process = True` saves primary, Compton and Rayleigh photons separately.
- `sim.run(start_new_process=True)` failed with that actor. Use one Python process per simulation.
- Volume rotations must be numpy arrays, not lists.
