# Results

Everything on this page is **simulated**. Every number comes from a file in `results/`. The Stage 1
files are written by the scripts. The Stage 0 file was put together separately: its GATE and RTK values
come from the output of the two Stage 0 scripts, and its SpekPy water transmissions come from a
separate calculation that is not in `scripts/` and is not used on this page.
There are no scatter-correction results yet.

## Summary

| Stage | Question | Answer |
|---|---|---|
| 0 | Do the tools work? | Yes |
| 1 | Without scatter, do we get the known attenuation back? | Yes, within 0.75 HU. Pass mark: 10 HU |
| 2 to 7 | | Not done yet |

## Stage 0: tool check

These runs only show that the tools work and how fast they are. They are **not** project results.

**RTK.** A sphere with a true attenuation of 0.0200 per mm was reconstructed as 0.0200 per mm.

**GATE.** A cone beam at 120 kVp hit a water cylinder. GATE recorded scattered and unscattered
photons separately. The scatter-to-primary ratio (SPR) is the scattered energy divided by the
unscattered energy, here in the central 4 x 4 cm of the detector.

| Water cylinder | SPR | Photons per second (2 cores) |
|---|---|---|
| 20 cm | 0.71 ± 0.02 | 427,000 |
| 24 cm | 1.08 ± 0.04 | 329,000 |

The ± values are statistical errors. There was no anti-scatter grid, no bow-tie filter and an
ideal detector. Source file: `results/stage0_checks.json`.

**What we learn:** already at 24 cm, the scatter signal is about as large as the primary signal.
So scatter is worth correcting.

## Stage 1: reconstruction without scatter

**Question.** If we scan a known object with no scatter and no noise, do we get the known
attenuation back?

**Method.** Water cylinders 16, 20 and 24 cm wide, each with 3 cm inserts of bone, fat and lung.
One photon energy, 60 keV. 720 views, 1 mm pixels, 1 mm voxels, FDK with a Hann window.

**Result: passed.** The worst average error in any region of any phantom is 0.75 HU.

![Input phantom, reconstruction, and error in each region](../figures/stage1_reconstruction.png)

*Left and middle: the 20 cm phantom. Right: average error in each region for three phantom sizes.
Bars show the voxel-to-voxel spread. The shaded band is the pass mark.*

The 20 cm phantom in numbers:

| Region | True (HU) | Reconstructed (HU) | Error (HU) | Voxel spread (HU) |
|---|---|---|---|---|
| Bone | 1935.5 | 1936.2 | +0.70 | 0.3 |
| Fat | −89.2 | −89.2 | +0.05 | 0.6 |
| Lung | −740.8 | −740.6 | +0.14 | 0.6 |
| Water, centre | 0.0 | 0.0 | −0.01 | 1.3 |
| Water, edge | 0.0 | 0.2 | +0.19 | 1.2 |

All three sizes:

| Region | Error at 16 cm (HU) | Error at 20 cm (HU) | Error at 24 cm (HU) |
|---|---|---|---|
| Bone | +0.73 | +0.70 | +0.75 |
| Fat | +0.03 | +0.05 | +0.01 |
| Lung | +0.13 | +0.14 | +0.08 |
| Water, centre | +0.04 | −0.01 | −0.06 |
| Water, edge | +0.14 | +0.19 | +0.03 |

### A problem we found and fixed

The first version had correct averages, but the image had fine ripples even though the data had
no noise. The cause was aliasing: the sampling was too coarse for the sharp edges.

| Views | Rays per pixel | Hann window | Largest spread (HU) | Worst average error (HU) |
|---|---|---|---|---|
| 360 | 1 | no | 17.0 | 0.27 |
| 360 | 1 | yes | 4.3 | 0.23 |
| 720 | 1 | no | 11.8 | 0.38 |
| 720 | 1 | yes | 2.8 | 0.26 |
| 720 | 3 | no | 7.6 | 0.77 |
| 720 | 3 | yes | 1.3 | 0.70 |

"Largest spread" is the largest voxel-to-voxel standard deviation in any region of the 20 cm
phantom. The first row is the first version. The last row is what we use now. Most of the
improvement comes from the Hann window. The average errors stay below 1 HU in every case, so an
average alone would have hidden the problem. Source file: `results/stage1_ripple_test.json`.

### What this does not show

- The same attenuation values go in and are used as the truth. This tests the geometry and the
  reconstruction. It does not test the physics. Stage 2 does that.
- There is one photon energy, so there is no beam hardening yet.
- There is no noise and no scatter yet.

### Checks

- Nine automated tests pass. One of them compares our ray lengths with a brute-force count.
- The attenuation values we typed in agree with SpekPy's own data within 1% from 30 to 100 keV.
- The numbers were repeated in a new, clean installation and did not change.
- Lung uses a density of 0.26 g/cm³, for lung filled with air. NIST lists lung tissue at
  1.05 g/cm³, which is lung without air.
