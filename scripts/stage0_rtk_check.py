"""Stage 0 tool check: RTK makes cone-beam projections of a known sphere,
reconstructs them with FDK, and we compare the result with the known value."""
import json, time

import itk
import numpy as np
from itk import RTK as rtk

F = itk.F
Img = itk.Image[F, 3]
SAD, SDD = 1000.0, 1500.0
N_PROJ, NU, NV, DU = 180, 200, 150, 2.0        # views, columns, rows, pixel (mm)
N_VOX, VOX = 128, 2.0                          # voxels per side, size (mm)
MU, RADIUS = 0.02, 80.0                        # 1/mm, mm


def constant(size, spacing):
    s = rtk.ConstantImageSource[Img].New()
    s.SetOrigin([-(n - 1) / 2 * d for n, d in zip(size, spacing)])
    s.SetSpacing(spacing); s.SetSize(size); s.SetConstant(0.0)
    return s


t0 = time.time()
geo = rtk.ThreeDCircularProjectionGeometry.New()
for k in range(N_PROJ):
    geo.AddProjection(SAD, SDD, k * 360.0 / N_PROJ)

sphere = rtk.RayEllipsoidIntersectionImageFilter[Img, Img].New()
stack = constant([NU, NV, N_PROJ], [DU, DU, 1.0])
sphere.SetInput(stack.GetOutput()); sphere.SetGeometry(geo)
sphere.SetDensity(MU); sphere.SetAxis([RADIUS] * 3); sphere.SetCenter([0, 0, 0])
sphere.Update()
t1 = time.time()

fdk = rtk.FDKConeBeamReconstructionFilter[Img, Img, F].New()
vol = constant([N_VOX] * 3, [VOX] * 3)
fdk.SetInput(0, vol.GetOutput()); fdk.SetInput(1, sphere.GetOutput()); fdk.SetGeometry(geo)
fdk.Update()
rec = itk.array_from_image(fdk.GetOutput())
t2 = time.time()

x = (np.arange(N_VOX) - (N_VOX - 1) / 2) * VOX
z, y, xx = np.meshgrid(x, x, x, indexing="ij")
r = np.sqrt(xx**2 + y**2 + z**2)
inside, mid = r < 0.8 * RADIUS, (r < 0.8 * RADIUS) & (np.abs(y) < 5)
print("RESULT " + json.dumps(dict(
    true_mu=MU, mean_midplane=float(rec[mid].mean()), mean_inside=float(rec[inside].mean()),
    sd_midplane=float(rec[mid].std()), project_s=t1 - t0, fdk_s=t2 - t1)))
