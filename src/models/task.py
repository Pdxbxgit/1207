from dataclasses import dataclass, field
from typing import List

from src.io.template_loader import DriftTemplate


@dataclass
class Task:
    site: str
    launch_day: int
    planes: List[int]
    template: DriftTemplate
    t_arr_days: List[int]
    n_batch_max: List[int]
    m_prop_batch: List[float]
    q_max: int
    launch_cost_musd: float
    prop_cost_musd: List[float]
    template_id: str = field(init=False)

    def __post_init__(self) -> None:
        self.template_id = self.template.template_id
