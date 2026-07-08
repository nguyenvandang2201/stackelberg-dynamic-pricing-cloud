"""Các thí nghiệm kiểm chứng tuyên bố của nghiên cứu.

Mỗi hàm trả về `pandas.DataFrame` (hoặc dataclass) để vừa in ra bảng, vừa dùng
trực tiếp cho module vẽ hình và xuất CSV.
"""

from __future__ import annotations

import time
from dataclasses import dataclass

import numpy as np
import pandas as pd

from .baselines import compare_with_static, static_pricing
from .config import (
    AlgorithmConfig,
    SystemConfig,
    random_config,
    scaled_demand,
    uniform_config,
)
from .equilibrium import stackelberg_equilibrium
from .model import all_consumers_response, apply_capacity_constraint, social_welfare

__all__ = [
    "UniquenessResult",
    "SensitivityResult",
    "demand_spike_analysis",
    "uniqueness_analysis",
    "scalability_analysis",
    "sensitivity_analysis",
]

DEFAULT_SPIKE_FACTORS: tuple[float, ...] = (1.0, 1.25, 1.5, 1.75, 2.0, 2.5, 3.0)
DEFAULT_PROVIDER_COUNTS: tuple[int, ...] = (2, 3, 5, 8, 10, 15)


def demand_spike_analysis(
    config: SystemConfig,
    spike_factors: tuple[float, ...] = DEFAULT_SPIKE_FACTORS,
    algo: AlgorithmConfig | None = None,
) -> pd.DataFrame:
    """Hiệu năng khi cầu đột biến: WTP nhân từ 1.0× đến 3.0×.

    Cầu đột biến trong thực tế xảy ra khi có sự kiện viral, batch processing cuối
    tháng, hoặc game/dApp mới ra mắt. Định giá tĩnh giữ nguyên giá nên bị nghẽn,
    còn Stackelberg tự nâng giá để phân bổ lại tài nguyên khan hiếm.

    Giá tĩnh baseline được giữ nguyên ở mức của kịch bản gốc — đúng với ý nghĩa
    "tĩnh": nhà cung cấp không kịp phản ứng với cầu mới.
    """
    algo = algo or AlgorithmConfig(max_iter=300)
    baseline_price = config.static_price

    rows = []
    for factor in spike_factors:
        spiked = scaled_demand(config, factor)
        dynamic = stackelberg_equilibrium(spiked, algo)
        static = static_pricing(spiked, price=baseline_price)
        rows.append(
            {
                "spike": factor,
                "price_dynamic": float(dynamic.prices.mean()),
                "price_static": baseline_price,
                "sw_dynamic": dynamic.social_welfare,
                "sw_static": static.social_welfare,
                "sw_gain_pct": compare_with_static(dynamic.social_welfare, static.social_welfare),
                "util_dynamic": dynamic.resource_util * 100.0,
                "util_static": static.resource_util * 100.0,
                "iterations": dynamic.iterations,
            }
        )
    return pd.DataFrame(rows)


@dataclass
class UniquenessResult:
    """Kết quả kiểm chứng tính duy nhất của điểm cân bằng."""

    equilibria: np.ndarray  # (n_trials, M)
    social_welfares: np.ndarray  # (n_trials,)

    @property
    def mean_prices(self) -> np.ndarray:
        return self.equilibria.mean(axis=0)

    @property
    def std_prices(self) -> np.ndarray:
        return self.equilibria.std(axis=0)

    @property
    def cv_percent(self) -> np.ndarray:
        """Hệ số biến thiên (%) của p* trên từng Provider."""
        return self.std_prices / self.mean_prices * 100.0

    @property
    def max_cv_percent(self) -> float:
        return float(self.cv_percent.max())

    def is_unique(self, threshold_pct: float = 1.0) -> bool:
        """Điểm cân bằng coi là duy nhất nếu mọi CV(p*_j) < `threshold_pct`."""
        return self.max_cv_percent < threshold_pct


def uniqueness_analysis(
    config: SystemConfig,
    n_trials: int = 20,
    seed: int = 100,
    algo: AlgorithmConfig | None = None,
) -> UniquenessResult:
    """Chạy thuật toán từ `n_trials` điểm khởi tạo ngẫu nhiên khác nhau.

    Nếu mọi lần chạy đều về cùng một p* thì điểm cân bằng là duy nhất — hệ quả
    của việc mỗi U_p,j đơn đỉnh theo p_j và ánh xạ best response là co (đảm bảo
    bởi damping α).
    """
    algo = algo or AlgorithmConfig(max_iter=400, tolerance=1e-5)
    rng = np.random.RandomState(seed)

    equilibria = np.empty((n_trials, config.n_providers))
    welfares = np.empty(n_trials)

    for trial in range(n_trials):
        initial = config.cv + rng.uniform(0.5, 8.0, config.n_providers)
        result = stackelberg_equilibrium(config, algo, initial_prices=initial)
        equilibria[trial] = result.prices
        welfares[trial] = result.social_welfare

    return UniquenessResult(equilibria=equilibria, social_welfares=welfares)


def scalability_analysis(
    provider_counts: tuple[int, ...] = DEFAULT_PROVIDER_COUNTS,
    n_consumers: int = 20,
    seed: int = 99,
    algo: AlgorithmConfig | None = None,
) -> pd.DataFrame:
    """Thời gian chạy và chất lượng nghiệm khi tăng số Provider M.

    N giữ cố định để tách riêng ảnh hưởng của M — mỗi vòng lặp giải M bài toán
    tối ưu một biến, nên chi phí kỳ vọng tăng gần tuyến tính theo M.
    """
    algo = algo or AlgorithmConfig(max_iter=300)

    rows = []
    for m in provider_counts:
        config = random_config(m, n_consumers, seed=seed)

        start = time.perf_counter()
        result = stackelberg_equilibrium(config, algo)
        elapsed = time.perf_counter() - start

        static = static_pricing(config)
        rows.append(
            {
                "M": m,
                "N": n_consumers,
                "iterations": result.iterations,
                "converged": result.converged,
                "runtime_s": elapsed,
                "sw_dynamic": result.social_welfare,
                "sw_static": static.social_welfare,
                "sw_gain_pct": compare_with_static(result.social_welfare, static.social_welfare),
                "util_dynamic": result.resource_util * 100.0,
            }
        )
    return pd.DataFrame(rows)


@dataclass
class SensitivityResult:
    """Lưới độ nhạy của điểm cân bằng theo WTP (w_i) và độ nhạy độ trễ (λ_i)."""

    wi_values: np.ndarray
    lambda_values: np.ndarray
    price_map: np.ndarray  # (len(wi), len(lambda))
    welfare_map: np.ndarray
    util_map: np.ndarray


def sensitivity_analysis(
    config: SystemConfig,
    wi_values: np.ndarray | None = None,
    lambda_values: np.ndarray | None = None,
    algo: AlgorithmConfig | None = None,
) -> SensitivityResult:
    """Quét lưới w_i × λ_i, ghi lại giá cân bằng, SW và hiệu suất tài nguyên.

    Mọi Consumer trong một ô lưới có cùng (w_i, λ_i) nên kết quả phản ánh riêng
    ảnh hưởng của hai tham số này, không lẫn với tính không đồng nhất giữa
    các Consumer.
    """
    algo = algo or AlgorithmConfig(max_iter=200)
    wi_values = np.linspace(4.0, 18.0, 10) if wi_values is None else np.asarray(wi_values)
    lambda_values = (
        np.linspace(0.02, 0.25, 10) if lambda_values is None else np.asarray(lambda_values)
    )

    shape = (len(wi_values), len(lambda_values))
    price_map = np.zeros(shape)
    welfare_map = np.zeros(shape)
    util_map = np.zeros(shape)

    for i, wi_val in enumerate(wi_values):
        for k, lam_val in enumerate(lambda_values):
            grid_config = uniform_config(config, wi_val, lam_val)
            result = stackelberg_equilibrium(grid_config, algo)
            price_map[i, k] = result.prices.mean()
            welfare_map[i, k] = result.social_welfare
            util_map[i, k] = result.resource_util * 100.0

    return SensitivityResult(
        wi_values=wi_values,
        lambda_values=lambda_values,
        price_map=price_map,
        welfare_map=welfare_map,
        util_map=util_map,
    )


def equilibrium_allocation_table(config: SystemConfig, prices: np.ndarray) -> pd.DataFrame:
    """Ma trận phân bổ x* dạng bảng có nhãn C1..CN × P1..PM."""
    x_matrix = apply_capacity_constraint(all_consumers_response(prices, config), config.r_max)
    return pd.DataFrame(
        x_matrix,
        index=[f"C{i + 1}" for i in range(config.n_consumers)],
        columns=[f"P{j + 1}" for j in range(config.n_providers)],
    )


def welfare_at(config: SystemConfig, prices: np.ndarray) -> float:
    """SW tại một vector giá bất kỳ (đã áp ràng buộc tài nguyên)."""
    x_matrix = apply_capacity_constraint(all_consumers_response(prices, config), config.r_max)
    return social_welfare(prices, x_matrix, config)
