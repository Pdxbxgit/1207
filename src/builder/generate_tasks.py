from math import floor
from typing import Dict, List, Tuple

from src.io.template_loader import DriftTemplate
from src.models.task import Task


PlaneTriple = Tuple[int, int, int]


def _plane_offset(delta_deg: float, num_planes: int) -> int:
    step_deg = 360.0 / num_planes
    return int(round(delta_deg / step_deg))


def generate_plane_triples(num_planes: int, template: DriftTemplate) -> List[PlaneTriple]:
    triples: List[PlaneTriple] = []
    offset2 = _plane_offset(template.delta_raan2_deg, num_planes)
    offset3 = _plane_offset(template.delta_raan3_deg, num_planes)
    for p1 in range(1, num_planes + 1):
        p2 = ((p1 + offset2 - 1) % num_planes) + 1
        p3 = ((p1 + offset3 - 1) % num_planes) + 1
        triples.append((p1, p2, p3))
    return triples


def _payload_mass(rocket_cfg: Dict[str, float], h_sep_km: float) -> float:
    base = rocket_cfg["payload_at_200km_kg"]
    slope = rocket_cfg["payload_slope_kg_per_km"]
    return base + slope * (h_sep_km - 200)


def _compute_task_capacity(rocket_cfg: Dict[str, float], sat_cfg: Dict[str, float], tpl: DriftTemplate) -> int:
    payload = _payload_mass(rocket_cfg, tpl.h_sep_km)
    m_sat = sat_cfg["m_dry_kg"] + max(tpl.m_prop_kg)
    return floor(payload / m_sat)


def _build_prop_costs(sat_cfg: Dict[str, float], tpl: DriftTemplate) -> List[float]:
    unit_cost = sat_cfg["fuel_cost_per_kg_musd"]
    return [unit_cost * m for m in tpl.m_prop_kg]


def _compute_arrival_days(launch_day: int, tpl: DriftTemplate) -> List[int]:
    return [launch_day + floor(t) for t in tpl.t_arr_days]


def generate_tasks(
    sites_cfg: Dict[str, Dict[str, float]],
    num_planes: int,
    templates: List[DriftTemplate],
    sat_cfg: Dict[str, float],
    rocket_cfg: Dict[str, float],
) -> List[Task]:
    tasks: List[Task] = []
    for tpl in templates:
        plane_triples = generate_plane_triples(num_planes, tpl)
        for site_id, site_info in sites_cfg.items():
            spacing = int(site_info["min_interval_days"])
            for triple in plane_triples:
                p1 = triple[0]
                launch_day = (p1 - 1) * spacing
                q_max = _compute_task_capacity(rocket_cfg, sat_cfg, tpl)
                total_template_capacity = sum(tpl.n_batch_max)
                if total_template_capacity > q_max:
                    continue
                prop_costs = _build_prop_costs(sat_cfg, tpl)
                t_arr_days = _compute_arrival_days(launch_day, tpl)
                tasks.append(
                    Task(
                        site=site_id,
                        launch_day=launch_day,
                        planes=list(triple),
                        template=tpl,
                        t_arr_days=t_arr_days,
                        n_batch_max=tpl.n_batch_max,
                        m_prop_batch=tpl.m_prop_kg,
                        q_max=q_max,
                        launch_cost_musd=float(rocket_cfg["launch_fixed_cost_musd"]),
                        prop_cost_musd=prop_costs,
                    )
                )
    return tasks
