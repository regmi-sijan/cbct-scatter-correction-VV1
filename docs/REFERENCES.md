# References

## Papers this project builds on

| Paper | What we take from it |
|---|---|
| Siewerdsen & Jaffray 2001, *Med Phys* 28:220. [doi](https://doi.org/10.1118/1.1339879) | Why scatter matters: scatter-to-primary ratio, cupping, loss of contrast-to-noise ratio |
| Zhu et al. 2009, *Med Phys* 36:2258. [doi](https://doi.org/10.1118/1.3130047) | Scan geometry. Subtracting an interpolated scatter estimate |
| Sun & Star-Lack 2010, *Phys Med Biol* 55:6695. [doi](https://doi.org/10.1088/0031-9155/55/22/007) | Scatter kernel superposition, the basis for Stage 4 |
| Bootsma et al. 2013, *Med Phys* 40:111901. [doi](https://doi.org/10.1118/1.4822484) | How coarsely scatter can be sampled, the basis for Stage 3 |
| Maier et al. 2018, *J Nondestruct Eval* 37:57. [doi](https://doi.org/10.1007/s10921-018-0507-z) | Deep scatter estimation, and the kernel formula used as its baseline |
| Nomura et al. 2019, *Med Phys* 46:3142. [doi](https://doi.org/10.1002/mp.13583) | A U-Net trained on GATE simulations, with separate test phantoms |
| Altunbas et al. 2021, *Med Phys*. [doi](https://doi.org/10.1002/mp.14681) | 2D anti-scatter grid with scatter sampling, for a later upgrade |
| Bayat et al. 2023, *Med Phys* 50:7980. [doi](https://doi.org/10.1002/mp.16681) | Definitions of HU non-uniformity and relative contrast-to-noise ratio. Water beam-hardening correction |
| Eldib et al. 2023, *Biomed Phys Eng Express*. [doi](https://doi.org/10.1088/2057-1976/acfb8a) | Second source for the geometry with a centred panel |

## Data

Attenuation values and tissue compositions: Hubbell & Seltzer, NIST Standard Reference
Database 126. [doi](https://dx.doi.org/10.18434/T4D01F)

## Tools

- GATE 10 (OpenGATE): Sarrut et al. 2022. [doi](https://doi.org/10.1088/1361-6560/ac8c83)
- RTK: Rit et al. 2014. [doi](https://doi.org/10.1088/1742-6596/489/1/012079)
- SpekPy: Poludniowski et al. 2021. [doi](https://doi.org/10.1002/mp.14945)
- FDK reconstruction: Feldkamp, Davis & Kress 1984. [doi](https://doi.org/10.1364/JOSAA.1.000612)
