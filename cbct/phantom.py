"""Phantoms made of upright cylinders, and exact ray lengths through them.

All cylinders stand along y, which is the rotation axis of the scanner.
Lengths are in mm. An insert replaces the water where it stands.
"""
from dataclasses import dataclass, field

import numpy as np


@dataclass
class Cylinder:
    material: str
    radius: float
    x: float = 0.0
    z: float = 0.0
    half_height: float = 120.0

    def chord(self, source, points):
        """Length of each straight ray source -> point inside this cylinder."""
        d = points - source
        length = np.linalg.norm(d, axis=-1)
        ox, oz = source[0] - self.x, source[2] - self.z
        # Side wall: solve |o + t d| = radius in the x-z plane for t.
        a = d[..., 0] ** 2 + d[..., 2] ** 2
        b = ox * d[..., 0] + oz * d[..., 2]
        c = ox**2 + oz**2 - self.radius**2
        disc = b**2 - a * c
        root = np.sqrt(np.maximum(disc, 0.0))
        t0, t1 = (-b - root) / a, (-b + root) / a
        # Flat ends: the ray must also be between y = -half_height and +half_height.
        dy = np.where(np.abs(d[..., 1]) < 1e-9, 1e-9, d[..., 1])
        ya, yb = (-self.half_height - source[1]) / dy, (self.half_height - source[1]) / dy
        t0 = np.maximum(t0, np.minimum(ya, yb))
        t1 = np.minimum(t1, np.maximum(ya, yb))
        return np.where(disc > 0, np.maximum(t1 - t0, 0.0), 0.0) * length


@dataclass
class Phantom:
    body: Cylinder
    inserts: list = field(default_factory=list)

    def path_lengths(self, source, points):
        """Millimetres of each material along each ray."""
        out = {self.body.material: self.body.chord(source, points)}
        for ins in self.inserts:
            length = ins.chord(source, points)
            out[self.body.material] = out[self.body.material] - length
            out[ins.material] = out.get(ins.material, 0.0) + length
        return out


def insert_phantom(diameter=200.0, insert_radius=15.0):
    """Water cylinder with one bone, one fat and one lung insert, 120 degrees apart."""
    ring = 0.55 * diameter / 2
    place = {"bone": 90, "fat": 210, "lung": 330}       # degrees in the x-z plane
    inserts = [Cylinder(m, insert_radius, ring * np.cos(np.radians(a)), ring * np.sin(np.radians(a)))
               for m, a in place.items()]
    return Phantom(Cylinder("water", diameter / 2), inserts)
