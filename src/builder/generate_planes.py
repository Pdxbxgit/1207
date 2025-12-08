from typing import List

from src.models.orbit_plane import OrbitPlane


def generate_planes(num_planes: int) -> List[OrbitPlane]:
    planes: List[OrbitPlane] = []
    for p in range(1, num_planes + 1):
        raan_deg = (p - 1) * 360.0 / num_planes
        planes.append(OrbitPlane(plane_id=p, raan_deg=raan_deg))
    return planes
