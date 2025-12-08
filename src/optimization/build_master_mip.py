from typing import Dict, List, Tuple

try:
    import pulp
except ImportError:  # pragma: no cover - handled at runtime
    pulp = None

from src.models.task import Task


VarMaps = Tuple[Dict[int, "pulp.LpVariable"], Dict[Tuple[int, int], "pulp.LpVariable"]]


def build_master_problem(
    tasks: List[Task],
    num_planes: int,
    sites_cfg: Dict[str, Dict[str, float]],
    conflicts: List[Tuple[int, int]],
    sats_per_plane: int,
):
    if pulp is None:
        raise ImportError("pulp is required for the MILP build but is not installed.")

    model = pulp.LpProblem("ConstellationDeployment", sense=pulp.LpMinimize)

    z_vars: Dict[int, pulp.LpVariable] = {}
    n_vars: Dict[Tuple[int, int], pulp.LpVariable] = {}

    for q_idx, task in enumerate(tasks):
        z_vars[q_idx] = pulp.LpVariable(f"z_{q_idx}", lowBound=0, upBound=1, cat="Binary")
        for b in range(3):
            n_vars[(q_idx, b)] = pulp.LpVariable(
                f"n_{q_idx}_{b}", lowBound=0, upBound=task.n_batch_max[b], cat="Integer"
            )

    for q_idx, task in enumerate(tasks):
        for b in range(3):
            model += n_vars[(q_idx, b)] <= task.n_batch_max[b] * z_vars[q_idx]
        model += pulp.lpSum([n_vars[(q_idx, b)] for b in range(3)]) <= task.q_max * z_vars[q_idx]

    for p in range(1, num_planes + 1):
        model += (
            pulp.lpSum(
                n_vars[(q_idx, b)]
                for q_idx, task in enumerate(tasks)
                for b in range(3)
                if task.planes[b] == p
            )
            == sats_per_plane
        ), f"plane_{p}_demand"

    for site_id, info in sites_cfg.items():
        model += (
            pulp.lpSum(z_vars[q_idx] for q_idx, task in enumerate(tasks) if task.site == site_id)
            <= info["max_launches"]
        ), f"site_{site_id}_max"

    for q1, q2 in conflicts:
        model += z_vars[q1] + z_vars[q2] <= 1

    cost_expr = pulp.lpSum(task.launch_cost_musd * z_vars[q_idx] for q_idx, task in enumerate(tasks))
    for q_idx, task in enumerate(tasks):
        for b in range(3):
            cost_expr += task.prop_cost_musd[b] * n_vars[(q_idx, b)]

    model += cost_expr

    return model, (z_vars, n_vars)
