from typing import Dict, List, Tuple

from src.models.task import Task


Solution = Tuple[Dict[int, int], Dict[Tuple[int, int], int]]


def _batch_index_for_plane(task: Task, plane: int) -> int:
    for idx, p in enumerate(task.planes):
        if p == plane:
            return idx
    return -1


def greedy_assign(tasks: List[Task], sites_cfg: Dict[str, Dict[str, float]], num_planes: int, sats_per_plane: int) -> Solution:
    remaining = {p: sats_per_plane for p in range(1, num_planes + 1)}
    z_star: Dict[int, int] = {}
    n_star: Dict[Tuple[int, int], int] = {}
    launches_used: Dict[str, int] = {site: 0 for site in sites_cfg}
    last_launch_day: Dict[str, int] = {site: -10**9 for site in sites_cfg}

    while True:
        target_plane = max(remaining, key=lambda p: remaining[p])
        if remaining[target_plane] <= 0:
            break

        candidate_indices = [idx for idx, task in enumerate(tasks) if target_plane in task.planes]
        candidate_indices.sort(key=lambda i: tasks[i].launch_day)

        chosen_idx = None
        for idx in candidate_indices:
            task = tasks[idx]
            site_cfg = sites_cfg[task.site]
            if launches_used[task.site] >= site_cfg["max_launches"]:
                continue
            if task.launch_day - last_launch_day[task.site] < site_cfg["min_interval_days"]:
                continue
            chosen_idx = idx
            break

        if chosen_idx is None:
            break

        task = tasks[chosen_idx]
        batch = _batch_index_for_plane(task, target_plane)
        allocations: List[int] = [0, 0, 0]
        main_allocation = min(task.n_batch_max[batch], remaining[target_plane], task.q_max)
        allocations[batch] = main_allocation
        capacity_left = task.q_max - main_allocation

        for b, plane in enumerate(task.planes):
            if b == batch or capacity_left <= 0:
                continue
            need = min(task.n_batch_max[b], remaining[plane])
            allocate = min(need, capacity_left)
            allocations[b] = allocate
            capacity_left -= allocate

        if sum(allocations) == 0:
            remaining[target_plane] = 0
            continue

        z_star[chosen_idx] = 1
        for b, count in enumerate(allocations):
            if count <= 0:
                continue
            n_star[(chosen_idx, b)] = n_star.get((chosen_idx, b), 0) + count
            remaining[task.planes[b]] -= count
        launches_used[task.site] += 1
        last_launch_day[task.site] = task.launch_day

        if all(val <= 0 for val in remaining.values()):
            break

    return z_star, n_star
