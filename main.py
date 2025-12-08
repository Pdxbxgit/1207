import json
from pathlib import Path
from typing import Dict, Tuple

from src.builder.conflicts import build_conflicts
from src.builder.generate_planes import generate_planes
from src.builder.generate_tasks import generate_tasks
from src.io.config_loader import load_json
from src.io.template_loader import load_templates
from src.optimization.build_master_mip import build_master_problem
from src.optimization.greedy_solver import greedy_assign
from src.postprocess.timeline import build_deployment_timeline, compute_completion_day
from src.postprocess.utility import build_utility_function, compute_cumulative_utility


ROOT = Path(__file__).parent


def extract_solution(model, z_vars: Dict[int, object], n_vars: Dict[Tuple[int, int], object]):
    z_star: Dict[int, int] = {}
    n_star: Dict[Tuple[int, int], int] = {}
    for idx, var in z_vars.items():
        z_star[idx] = int(round(var.value()))
    for key, var in n_vars.items():
        n_star[key] = int(round(var.value()))
    return z_star, n_star


def save_solution(path: Path, tasks, z_star, n_star, cumulative, completion_day, j2_value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    records = []
    for idx, task in enumerate(tasks):
        if z_star.get(idx, 0) <= 0:
            continue
        record = {
            "task_id": idx,
            "site": task.site,
            "launch_day": task.launch_day,
            "template": task.template_id,
            "planes": task.planes,
            "batches": [],
        }
        for b in range(3):
            record["batches"].append(
                {
                    "batch": b + 1,
                    "n_sats": n_star.get((idx, b), 0),
                    "arrival_day": task.t_arr_days[b],
                    "prop_mass_kg": task.m_prop_batch[b],
                }
            )
        records.append(record)

    output = {
        "selected_tasks": records,
        "deployment": cumulative,
        "completion_day": completion_day,
        "cumulative_utility": j2_value,
    }

    with path.open("w", encoding="utf-8") as f:
        json.dump(output, f, indent=2)


def main() -> None:
    cons_cfg = load_json(ROOT / "config/constellation.json")
    rocket_cfg = load_json(ROOT / "config/rocket.json")
    sat_cfg = load_json(ROOT / "config/satellite.json")
    sites_cfg = load_json(ROOT / "config/launch_sites.json")
    utility_cfg = load_json(ROOT / "config/utility_model.json")

    generate_planes(cons_cfg["num_planes"])  # planes are implicit in indexing
    templates = load_templates(ROOT / "data/three_drift_library.csv")
    tasks = generate_tasks(sites_cfg, cons_cfg["num_planes"], templates, sat_cfg, rocket_cfg)
    conflicts = build_conflicts(tasks, sites_cfg)

    z_star: Dict[int, int]
    n_star: Dict[Tuple[int, int], int]
    try:
        import pulp

        model, (z_vars, n_vars) = build_master_problem(
            tasks=tasks,
            num_planes=cons_cfg["num_planes"],
            sites_cfg=sites_cfg,
            conflicts=conflicts,
            sats_per_plane=cons_cfg["sats_per_plane"],
        )
        model.solve(pulp.PULP_CBC_CMD(msg=False))
        z_star, n_star = extract_solution(model, z_vars, n_vars)
        objective_value = pulp.value(model.objective)
    except ImportError:
        # Fallback greedy allocator when pulp is not installed in the environment
        z_star, n_star = greedy_assign(
            tasks, sites_cfg, cons_cfg["num_planes"], cons_cfg["sats_per_plane"]
        )
        objective_value = 0.0
        model = None

    cumulative = build_deployment_timeline(tasks, n_star, cons_cfg["mission_days"])
    completion_day = compute_completion_day(cumulative, cons_cfg["total_sats"])
    U = build_utility_function(utility_cfg)
    j2_value = compute_cumulative_utility(
        cumulative, U, cons_cfg["time_step_days"], cons_cfg["total_sats"]
    )

    save_solution(ROOT / "output/solution.json", tasks, z_star, n_star, cumulative, completion_day, j2_value)

    print(f"Objective value: {objective_value:.2f} MUS$")
    print(f"Completion day: {completion_day} (of {cons_cfg['mission_days']})")
    print(f"Cumulative utility: {j2_value:.4f}")


if __name__ == "__main__":
    main()
