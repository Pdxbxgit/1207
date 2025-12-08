from itertools import combinations
from typing import Dict, List, Tuple

from src.models.task import Task


ConflictPair = Tuple[int, int]


def build_conflicts(tasks: List[Task], sites_cfg: Dict[str, Dict[str, float]]) -> List[ConflictPair]:
    conflicts: List[ConflictPair] = []
    tasks_by_site: Dict[str, List[Tuple[int, Task]]] = {}
    for idx, task in enumerate(tasks):
        tasks_by_site.setdefault(task.site, []).append((idx, task))

    for site_id, site_tasks in tasks_by_site.items():
        min_interval = sites_cfg[site_id]["min_interval_days"]
        for (idx1, t1), (idx2, t2) in combinations(site_tasks, 2):
            if 0 < abs(t1.launch_day - t2.launch_day) < min_interval:
                conflicts.append((idx1, idx2))
    return conflicts
