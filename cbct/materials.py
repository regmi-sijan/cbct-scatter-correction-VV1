"""Attenuation of the phantom materials.

Mass attenuation coefficients (cm2/g) are copied from NIST Standard Reference
Database 126 (Hubbell & Seltzer), tables for water and the ICRU-44 tissues:
https://pml.nist.gov/PhysRefData/XrayMassCoef/tab4.html
"""
import numpy as np

ENERGY_KEV = np.array([20, 30, 40, 50, 60, 80, 100, 150], float)
MASS_ATTENUATION = {                                    # cm2/g
    "water": [0.8096, 0.3756, 0.2683, 0.2269, 0.2059, 0.1837, 0.1707, 0.1505],
    "fat":   [0.5677, 0.3063, 0.2396, 0.2123, 0.1974, 0.1800, 0.1688, 0.1500],
    "bone":  [4.001, 1.331, 0.6655, 0.4242, 0.3148, 0.2229, 0.1855, 0.1480],
    "lung":  [0.8316, 0.3815, 0.2699, 0.2270, 0.2053, 0.1826, 0.1695, 0.1493],
}
# g/cm3. NIST lists lung TISSUE at 1.05. Real lung is mostly air, so we use
# 0.26, a typical density of inflated lung. This is our choice, not a NIST value.
DENSITY = {"water": 1.000, "fat": 0.950, "bone": 1.920, "lung": 0.26}


def mu(material, energy_keV):
    """Linear attenuation coefficient in 1/mm (log-log interpolation in energy)."""
    table = np.log(MASS_ATTENUATION[material])
    m = np.exp(np.interp(np.log(energy_keV), np.log(ENERGY_KEV), table))
    return m * DENSITY[material] / 10.0                 # 1/cm -> 1/mm


def to_hu(mu_value, mu_water):
    """Hounsfield units: water is 0, vacuum is -1000."""
    return 1000.0 * (mu_value - mu_water) / mu_water
