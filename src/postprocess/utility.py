import math
from typing import Callable, Dict, List


def build_utility_function(model_cfg: Dict) -> Callable[[float], float]:
    model_type = model_cfg.get("type", "log_poly")
    coeffs: List[float] = model_cfg.get("coeffs", [])

    if model_type == "log_poly":
        a0, a1, a2 = coeffs

        def U(n: float) -> float:
            if n <= 0:
                return 0.0
            x = math.log(n)
            return a0 + a1 * x + a2 * x * x

        return U

    raise ValueError(f"Unsupported utility model type: {model_type}")


def compute_cumulative_utility(cumulative: List[int], U: Callable[[float], float], dt: float, total_sats: int) -> float:
    value = 0.0
    for n in cumulative:
        ratio = n / total_sats
        value += U(ratio) * dt
    return value
