# Future updates and upgrades

None of this exists yet. Effort is our own rough guess: small is days, medium is weeks, large is
months.

## Next: finish the plan

Stages 2 to 7 in [PLAN.md](PLAN.md) come first. Nothing below starts before Stage 6 is done.

## Upgrade 1: a more realistic scanner

| Upgrade | Why | Effort |
|---|---|---|
| Anti-scatter grid, 1D then 2D | Clinical scanners use grids. 2D grids remove much more scatter (Altunbas 2021, Bayat 2023) | Medium |
| Bow-tie filter | Changes both the beam and the scatter pattern | Small |
| Detector model: energy response, blur, electronic noise | The first version counts all arriving energy perfectly | Medium |
| Shifted panel | A centred panel sees 26 cm. A 16 cm shift, as in Zhu 2009, sees about 46 cm, enough for a pelvis-size phantom | Medium |

## Upgrade 2: more realistic objects

| Upgrade | Why | Effort |
|---|---|---|
| Spheres, ellipses and off-centre shapes | Simple cylinders are too regular to train or test a network well | Small |
| Body-shaped phantoms from public data with a clear license | Tests whether the methods survive real anatomy | Medium |
| Breathing motion | Motion and scatter happen together in the chest. This can use ideas from [mri-radial-motion-recon](https://github.com/regmi-sijan/mri-radial-motion-recon) | Large |

## Upgrade 3: better corrections

| Upgrade | Why | Effort |
|---|---|---|
| Kernels that adapt to thickness | Sun 2010 found them clearly better than fixed kernels | Medium |
| Physics-guided network that corrects the kernel estimate | May need less training data | Medium |
| Uncertainty map from the network | Shows where the correction should not be trusted | Medium |
| Iterative reconstruction | Reduces the noise that scatter correction amplifies | Medium |

## Upgrade 4: from image quality to treatment

| Upgrade | Why | Effort |
|---|---|---|
| Dose calculation on corrected images | Links HU error to an error in dose, which is what a clinic needs | Large |
| Test on a real phantom scan | A simulation cannot prove that a method works on a machine | Large, needs a scanner |

## Upgrade 5: software

| Upgrade | Why | Effort |
|---|---|---|
| Run the tests on GitHub after every change | Finds mistakes early | Small |
| Faster scatter simulation with variance reduction | Allows more phantoms for training | Medium |
| Archive a release with a DOI | Makes the work easy to cite | Small |

## Versions

| Version | Content |
|---|---|
| VV1 (December 2026) | Stages 0 and 1: plan, tool check, reconstruction without scatter |
| Later | One version after each group of finished stages |
