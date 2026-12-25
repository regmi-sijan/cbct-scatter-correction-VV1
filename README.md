# Scatter correction in cone-beam CT (simulation study)

**Question:** how much does scattered X-ray radiation damage cone-beam CT (CBCT) images,
and how well can simple corrections and one small neural network repair them?

In a real scan, the true scatter cannot be known exactly. In a simulation it can. So every
correction in this project can be tested against the truth.

> **Status, December 2026: work in progress.** Stages 0 and 1 are finished. Stages 2 to 7 are still to do.
> There are no scatter-correction results yet.
> Everything here is simulated. No patient data is used.

## Why it matters

A CBCT scanner on a radiotherapy machine takes a 3D image just before treatment. Many X-rays
bounce inside the patient and reach the detector from the wrong direction. This is scatter.
It adds a false signal, so the image shows wrong density values and dark shading. That limits
the use of CBCT for dose calculation and for adapting the treatment plan.

## Workflow

```mermaid
flowchart TD
    P["Phantom<br/>water, bone, fat, lung"]:::done
    X["X-ray spectrum, 125 kVp<br/>SpekPy"]:::todo
    R["Ray tracing<br/>primary image, noise-free"]:::done
    G["GATE / GEANT4<br/>scatter image"]:::todo
    S["Primary + scatter + photon noise"]:::todo
    C["Correction<br/>none, constant, kernel, U-Net"]:::todo
    F["FDK reconstruction<br/>RTK"]:::done
    T["Reference image<br/>primary only, FDK"]:::done
    M["Compare<br/>HU error, uniformity, contrast-to-noise"]:::todo

    P --> R
    P --> G
    X --> R
    X --> G
    R --> S
    G --> S
    S --> C --> F --> M
    R --> T --> M

    classDef done fill:#1B6CA8,stroke:#0F3F63,color:#FFFFFF
    classDef todo fill:#F2F2F2,stroke:#6B6B6B,color:#111111,stroke-dasharray: 5 4
```

Solid blue boxes work now (at one photon energy). Dashed grey boxes are planned.
Details: [docs/WORKFLOW.md](docs/WORKFLOW.md).

## Results so far

**Stage 1 passed.** With no scatter, the reconstruction gives back the known attenuation
values. The worst average error is 0.75 HU. Our pass mark was 10 HU.

![Input phantom, reconstruction, and error in each region](figures/stage1_reconstruction.png)

*Simulated, 60 keV, no scatter, no noise. Left and middle: the 20 cm phantom. Right: average
error in each region for three phantom sizes. Bars show the voxel-to-voxel spread.*

| Region | True (HU) | Reconstructed (HU) | Error (HU) | Voxel spread (HU) |
|---|---|---|---|---|
| Bone | 1935.5 | 1936.2 | +0.70 | 0.3 |
| Fat | −89.2 | −89.2 | +0.05 | 0.6 |
| Lung | −740.8 | −740.6 | +0.14 | 0.6 |
| Water, centre | 0.0 | 0.0 | −0.01 | 1.3 |
| Water, edge | 0.0 | 0.2 | +0.19 | 1.2 |

All numbers, and what they do not show: [docs/RESULTS.md](docs/RESULTS.md).

## Stages

| Stage | What it does | Status |
|---|---|---|
| 0 | Plan, tool check, timing | Done |
| 1 | Reconstruction without scatter | Done, passed |
| 2 | GEANT4 against NIST attenuation in water | Next |
| 3 | Simulate the scatter and measure the damage | Planned |
| 4 | Simple corrections: constant and kernel | Planned |
| 5 | Small neural network | Planned |
| 6 | Compare all methods on unseen phantoms | Planned |
| 7 | Final figures and technical note | Planned |

Pass marks and time estimates: [docs/PLAN.md](docs/PLAN.md).
Ideas for later: [docs/ROADMAP.md](docs/ROADMAP.md).

## Quick start

You need Python 3.13. No GPU is needed. From the repository folder:

```bash
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python -m pytest tests                        # automated checks, under a minute
python scripts/stage1_reconstruction.py       # Stage 1, 1 to 2 minutes
```

The GATE script downloads about 2 GB of GEANT4 data the first time it runs. Stage 1 does not
need it. All scripts are listed in [docs/WORKFLOW.md](docs/WORKFLOW.md).

## Folder layout

```text
cbct/        the code: materials, phantom, scan geometry, reconstruction
scripts/     one script per task, named by stage
tests/       automated checks
results/     numbers from the runs (JSON) and image slices (NPZ); units in docs/WORKFLOW.md
figures/     figures made from results/
docs/        plan, workflow, results, roadmap, references
```

## Limits

- One simple phantom type so far, 16 to 24 cm wide.
- No anti-scatter grid, bow-tie filter, detector blur or motion. A clinical scan has these,
  so scatter numbers from this project will not match a clinic directly.
- Stage 1 uses the same attenuation values as input and as truth. It tests the geometry and
  the reconstruction, not the physics.

## Credits

The methods build on published work, listed in [docs/REFERENCES.md](docs/REFERENCES.md).
Tools: [GATE 10](https://doi.org/10.1088/1361-6560/ac8c83),
[RTK](https://doi.org/10.1088/1742-6596/489/1/012079) and
[SpekPy](https://doi.org/10.1002/mp.14945).
Attenuation data: [NIST](https://dx.doi.org/10.18434/T4D01F).
Code and documents were written with the help of Claude, an AI assistant by Anthropic.

Author: Sijan Regmi. License: [MIT](LICENSE).
