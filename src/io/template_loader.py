import csv
from dataclasses import dataclass
from pathlib import Path
from typing import List


@dataclass
class DriftTemplate:
    template_id: str
    delta_raan2_deg: float
    delta_raan3_deg: float
    h_sep_km: float
    h_drift_low_km: float
    h_drift_med_km: float
    delta_h_phase_km: float
    t_phase_max_days: float
    t_arr_days: List[float]
    dv_mps: List[float]
    m_prop_kg: List[float]
    n_batch_max: List[int]


def load_templates(path: str | Path) -> List[DriftTemplate]:
    path = Path(path)
    templates: List[DriftTemplate] = []
    with path.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            templates.append(
                DriftTemplate(
                    template_id=row["template_id"],
                    delta_raan2_deg=float(row["delta_raan2_deg"]),
                    delta_raan3_deg=float(row["delta_raan3_deg"]),
                    h_sep_km=float(row["h_sep_km"]),
                    h_drift_low_km=float(row["h_drift_low_km"]),
                    h_drift_med_km=float(row["h_drift_med_km"]),
                    delta_h_phase_km=float(row["Delta_h_phase_km"]),
                    t_phase_max_days=float(row["T_phase_max_days"]),
                    t_arr_days=[
                        float(row["t_arr_batch1_days"]),
                        float(row["t_arr_batch2_days"]),
                        float(row["t_arr_batch3_days"]),
                    ],
                    dv_mps=[
                        float(row["dv_batch1_mps"]),
                        float(row["dv_batch2_mps"]),
                        float(row["dv_batch3_mps"]),
                    ],
                    m_prop_kg=[
                        float(row["m_prop_batch1_kg"]),
                        float(row["m_prop_batch2_kg"]),
                        float(row["m_prop_batch3_kg"]),
                    ],
                    n_batch_max=[
                        int(row["N_batch1"]),
                        int(row["N_batch2"]),
                        int(row["N_batch3"]),
                    ],
                )
            )
    return templates
