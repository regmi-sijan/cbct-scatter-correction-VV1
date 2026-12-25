"""Scan geometry, noise-free projections and FDK reconstruction (RTK).

Geometry: source to axis 100 cm, source to detector 150 cm (Zhu et al. 2009,
doi 10.1118/1.3130047; Eldib et al. 2023, doi 10.1088/2057-1976/acfb8a).
"""
import itk
import numpy as np
from itk import RTK as rtk

from .materials import mu

F = itk.F
Img = itk.Image[F, 3]
SAD, SDD = 1000.0, 1500.0                 # mm
PANEL = (400.0, 300.0)                    # mm, across (u) and along the axis (v)


def make_geometry(n_views=720):
    geo = rtk.ThreeDCircularProjectionGeometry.New()
    for k in range(n_views):
        geo.AddProjection(SAD, SDD, k * 360.0 / n_views)
    return geo


def panel_axes(pixel):
    nu, nv = int(round(PANEL[0] / pixel)), int(round(PANEL[1] / pixel))
    return (np.arange(nu) - (nu - 1) / 2) * pixel, (np.arange(nv) - (nv - 1) / 2) * pixel


def rays(geo, view, u, v):
    """Source position and pixel centres in room coordinates.
    We ask RTK for them, so our ray tracing cannot disagree with RTK's geometry."""
    m = geo.GetProjectionCoordinatesToFixedSystemMatrix(view)
    m = np.array([[m(i, j) for j in range(4)] for i in range(3)])
    s = geo.GetSourcePosition(view)
    uu, vv = np.meshgrid(u, v)
    pts = uu[..., None] * m[:, 0] + vv[..., None] * m[:, 1] + m[:, 3]
    return np.array([s[0], s[1], s[2]], float), pts


def project_mono(phantom, geo, energy_keV, pixel=1.0, rays_across=3):
    """Line integrals -ln(I/I0) for one photon energy; no scatter, no noise.

    A real pixel collects X-rays over its whole width. So we send a few rays
    across each pixel and average their intensities. One ray is enough along the
    axis, because the cylinders do not change in that direction."""
    u, v = panel_axes(pixel)
    shifts = ((np.arange(rays_across) + 0.5) / rays_across - 0.5) * pixel
    n = len(geo.GetGantryAngles())
    out = np.empty((n, len(v), len(u)), np.float32)
    for k in range(n):
        intensity = 0.0
        for du in shifts:
            source, pts = rays(geo, k, u + du, v)
            lengths = phantom.path_lengths(source, pts)
            intensity = intensity + np.exp(-sum(mu(m, energy_keV) * L for m, L in lengths.items()))
        out[k] = -np.log(intensity / rays_across)
    return out


def fdk(line_integrals, geo, pixel=1.0, voxel=1.0, n_xz=256, n_y=41, hann=1.0):
    """FDK reconstruction. Returns attenuation in 1/mm as an array [z, y, x].
    hann = cut frequency of the Hann window as a fraction of the Nyquist limit
    (0 = plain ramp filter). It removes detail finer than the voxels can show."""
    u, v = panel_axes(pixel)
    proj = itk.image_from_array(np.ascontiguousarray(line_integrals, np.float32))
    proj.SetSpacing([pixel, pixel, 1.0])
    proj.SetOrigin([float(u[0]), float(v[0]), 0.0])
    size = [n_xz, n_y, n_xz]
    vol = rtk.ConstantImageSource[Img].New()
    vol.SetSize(size); vol.SetSpacing([voxel] * 3); vol.SetConstant(0.0)
    vol.SetOrigin([-(n - 1) / 2 * voxel for n in size])
    f = rtk.FDKConeBeamReconstructionFilter[Img, Img, F].New()
    f.SetInput(0, vol.GetOutput()); f.SetInput(1, proj); f.SetGeometry(geo)
    f.GetRampFilter().SetHannCutFrequency(hann)
    f.Update()
    return itk.array_from_image(f.GetOutput()).copy()


def voxel_axis(n, voxel=1.0):
    return (np.arange(n) - (n - 1) / 2) * voxel
