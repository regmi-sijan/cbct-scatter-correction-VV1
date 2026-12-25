# Plan

**Question.** How much does scatter damage CBCT images, and how well do a constant, a kernel
and one small neural network repair them? Everything is simulated, so the true scatter is known.

**Main idea.** Ray tracing makes the primary (unscattered) image. It is fast and noise-free.
GATE is used only for the slow part, the scatter. We add the two, add photon noise, correct,
reconstruct with FDK, and compare with the primary-only reconstruction of the same beam. That
reference already contains beam hardening, so the difference that is left is scatter.

## Setup

| Item | Choice | Source |
|---|---|---|
| Source to axis, source to detector | 100 cm, 150 cm | Zhu 2009; Eldib 2023 |
| Panel | 40 x 30 cm, centred | Zhu 2009 (39.7 x 29.8 cm, but shifted sideways) |
| Views | 720 over a full turn | Zhu 2009 used about 680 |
| Tube voltage | 125 kVp | Zhu 2009; Bayat 2023; Eldib 2023 |
| Phantoms | invented, 16 to 24 cm wide | a centred 40 cm panel sees 26 cm |
| Left out at first | grid, bow-tie, detector blur, image lag, motion | our simplification |

Full references: [REFERENCES.md](REFERENCES.md).

## Stages and pass marks

The pass marks are our own choices, set before each stage.

| Stage | Work | Pass mark | Status |
|---|---|---|---|
| 0 | Check tools, read papers, time a test run | Tools run and give sensible numbers | Done |
| 1 | Reconstruct a water cylinder with bone, fat and lung inserts at 60 keV | Every insert within 10 HU of its input | Passed |
| 2 | Narrow beam in water at 5 energies, 30 to 120 keV | Within 2% of NIST, with statistical errors shown | Next |
| 3 | Simulate scatter with 24 views and 1 cm pixels, then smooth and interpolate | Ray-traced and GATE primary agree within statistics. The shortcut changes the image by less than 5 HU against a 48-view reference | Planned |
| 4 | No correction, constant, and kernel (after Sun 2010 and Maier 2018), tuned on training phantoms only | The kernel recovers the scatter of a plain water cylinder | Planned |
| 5 | Small U-Net: projection in, scatter out (idea from Maier 2018 and Nomura 2019) | Kept only if it beats the kernel on unseen phantoms by more than the uncertainty | Planned |
| 6 | HU error, non-uniformity and contrast-to-noise ratio, five repeats, failure cases | All methods tested on the same unseen phantoms | Planned |
| 7 | Final figures, tests and a two-page technical note | Another person can repeat the results | Planned |

In Stage 3, the sampling is finer than the 5 cm and 25 degrees that Bootsma 2013 found to be
enough. In Stage 5, about 24 phantoms are split 16 / 4 / 4 into training, validation and test.
A phantom is never in two groups.

In Stages 4 to 6 the ranking of the methods is a result, not a pass mark. If the network loses,
we report that.

## Computing time

Measured on 2 CPU cores with 20 million photons per view: about 1 minute per view.

| Job | Views | Time on 2 cores |
|---|---|---|
| Stage 1, one phantom | 720 (ray tracing only) | 1 to 2 minutes |
| Stage 3, main scan | 24 | about 0.4 hours |
| Stage 3, reference scan | 48 | about 0.8 hours |
| Stage 5, training data | 24 phantoms x 24 views | about 10 hours |

The Stage 3 and Stage 5 times are estimates from the measured speed.

## Main risks

- **Beam hardening looks like scatter.** Both make the centre of the image too dark. The
  primary-only reference separates them.
- **More scatter than in a clinic.** We have no anti-scatter grid. We must say so with every number.
- **Small training set.** 24 phantoms may be too few for the network.
