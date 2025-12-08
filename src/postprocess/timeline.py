from typing import Dict, List, Tuple

from src.models.task import Task


def build_deployment_timeline(tasks: List[Task], n_star: Dict[Tuple[int, int], float], mission_days: int) -> List[int]:
    delta_n = [0] * (mission_days + 1)
    for (task_idx, batch), count in n_star.items():
        if count <= 0:
            continue
        arrival_day = tasks[task_idx].t_arr_days[batch]
        if 0 <= arrival_day <= mission_days:
            delta_n[arrival_day] += int(round(count))

    cumulative = [0] * (mission_days + 1)
    cumulative[0] = delta_n[0]
    for day in range(1, mission_days + 1):
        cumulative[day] = cumulative[day - 1] + delta_n[day]
    return cumulative


def compute_completion_day(cumulative: List[int], total_sats: int) -> int:
    for day, n in enumerate(cumulative):
        if n >= total_sats:
            return day
    return len(cumulative) - 1
