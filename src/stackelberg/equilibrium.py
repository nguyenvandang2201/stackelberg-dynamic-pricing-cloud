"""Thuật toán tìm điểm cân bằng Stackelberg bằng Backward Induction.

Quy trình (Chương 5):
1. Giai đoạn 2 (Follower): với mỗi vector giá p, Consumer chọn x*(p) theo best response.
2. Giai đoạn 1 (Leader): biết x*(p), mỗi Provider chọn p_j tối đa hoá U_p,j.
3. Lặp lại theo kiểu Gauss–Seidel với giảm xóc (damping) tới khi ||Δp|| < ε.

Bài toán ở Giai đoạn 1 được giải bằng Brent's method trên U_p,j(p_j) thay vì
giải trực tiếp FOC (Eq. 5.3): hai cách cho cùng nghiệm vì U_p,j đơn đỉnh theo
p_j, nhưng tối ưu trực tiếp còn xử lý được cả ràng buộc tài nguyên R_max,j —
điểm mà FOC dạng đóng không mô tả.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from scipy.optimize import minimize_scalar

from .config import AlgorithmConfig, SystemConfig
from .model import (
    all_consumers_response,
    apply_capacity_constraint,
    resource_utilization,
    social_welfare,
    total_consumer_surplus,
    total_provider_profit,
)

__all__ = [
    "ConvergenceHistory",
    "EquilibriumResult",
    "provider_optimal_price",
    "provider_foc_residual",
    "stackelberg_equilibrium",
]


@dataclass
class ConvergenceHistory:
    """Lịch sử các đại lượng theo từng vòng lặp."""

    prices: list[np.ndarray] = field(default_factory=list)
    social_welfare: list[float] = field(default_factory=list)
    provider_profit: list[float] = field(default_factory=list)
    consumer_surplus: list[float] = field(default_factory=list)
    resource_util: list[float] = field(default_factory=list)
    convergence_gap: list[float] = field(default_factory=list)

    def __len__(self) -> int:
        return len(self.convergence_gap)

    @property
    def price_matrix(self) -> np.ndarray:
        """Lịch sử giá dạng ma trận (n_iter, M), bỏ giá khởi tạo."""
        return np.array(self.prices[1:]) if len(self.prices) > 1 else np.empty((0, 0))


@dataclass
class EquilibriumResult:
    """Kết quả một lần chạy thuật toán."""

    prices: np.ndarray
    allocation: np.ndarray
    history: ConvergenceHistory
    converged: bool
    iterations: int

    @property
    def social_welfare(self) -> float:
        return self.history.social_welfare[-1]

    @property
    def provider_profit(self) -> float:
        return self.history.provider_profit[-1]

    @property
    def consumer_surplus(self) -> float:
        return self.history.consumer_surplus[-1]

    @property
    def resource_util(self) -> float:
        """Tỉ lệ sử dụng tài nguyên tại điểm cân bằng, trong [0, 1]."""
        return self.history.resource_util[-1]

    @property
    def demand_per_provider(self) -> np.ndarray:
        """Tổng tài nguyên bán được của từng Provider, shape (M,)."""
        return self.allocation.sum(axis=0)


def choke_price(j: int, config: SystemConfig) -> float:
    """Giá cao nhất mà Provider j còn bán được hàng (choke price).

    Consumer i chỉ mua từ j khi w_i / (p_j + λ_i·d_ij) > 1, tức p_j < w_i − λ_i·d_ij.
    Vượt qua max_i(w_i − λ_i·d_ij) thì cầu tại j bằng 0 với mọi Consumer.
    """
    return float(np.max(config.wi - config.lambda_i * config.d_ij[:, j]))


def provider_optimal_price(
    j: int,
    prices_current: np.ndarray,
    config: SystemConfig,
    algo: AlgorithmConfig | None = None,
    grid_points: int = 64,
) -> float:
    """Giá tối ưu của Provider j khi giá các Provider khác được giữ cố định.

    Tối đa hoá U_p,j(p_j) = (p_j − c_v,j)·min(Σ_i x_ij*(p), R_max,j).

    Khoảng tìm kiếm được chặn trên bởi choke price: phía trên nó lợi nhuận phẳng
    bằng 0, và Brent's method trên vùng phẳng đó có thể dừng ở một điểm bất kỳ —
    đúng là lỗi làm giá cân bằng sai ở các kịch bản WTP thấp. Sau khi chặn, ta
    quét thô rồi tinh chỉnh cục bộ để tránh cả trường hợp hàm lợi nhuận nhiều đỉnh
    (xảy ra khi từng Consumer lần lượt rút khỏi thị trường tạo các điểm gấp khúc).
    """
    algo = algo or AlgorithmConfig()
    cv_j = float(config.cv[j])
    r_max_j = float(config.r_max[j])
    trial_prices = np.asarray(prices_current, dtype=float).copy()

    def neg_profit(pj: float) -> float:
        trial_prices[j] = pj
        x_matrix = all_consumers_response(trial_prices, config)
        demand_j = min(float(x_matrix[:, j].sum()), r_max_j)
        return -(pj - cv_j) * demand_j

    lo = cv_j + 0.01
    hi = min(cv_j + algo.price_search_span, choke_price(j, config))
    if hi <= lo:
        # Không mức giá nào có lãi (chi phí đã vượt WTP cao nhất): giữ giá sàn.
        return lo

    grid = np.linspace(lo, hi, grid_points)
    values = [neg_profit(p) for p in grid]
    k = int(np.argmin(values))
    bracket = (grid[max(k - 1, 0)], grid[min(k + 1, grid_points - 1)])
    if bracket[1] <= bracket[0]:
        return float(grid[k])

    result = minimize_scalar(
        neg_profit,
        bounds=bracket,
        method="bounded",
        options={"xatol": 1e-7, "maxiter": 500},
    )
    # Chỉ nhận nghiệm tinh chỉnh nếu nó thực sự tốt hơn điểm lưới tốt nhất.
    return float(result.x) if result.fun <= values[k] else float(grid[k])


def provider_foc_residual(
    j: int,
    prices: np.ndarray,
    config: SystemConfig,
) -> float:
    """Sai số của điều kiện tối ưu bậc nhất (FOC, Eq. 5.3) tại Provider j.

    FOC:  Σ_i (w_i/(p_j + λ_i·d_ij) - 1) = (p_j - c_v,j)·Σ_i w_i/(p_j + λ_i·d_ij)²

    Chỉ tổng trên tập N_j = {i : x_ij > 0} (các Consumer thực sự mua từ j). Trả
    về (trái - phải); tại nghiệm nội (không chạm ràng buộc R_max) giá trị ≈ 0.
    Hàm này dùng để kiểm chứng nghiệm số, không tham gia vòng lặp.
    """
    prices = np.asarray(prices, dtype=float)
    p_eff = prices[j] + config.lambda_i * config.d_ij[:, j]
    active = config.wi / p_eff - 1.0 > 0.0
    if not np.any(active):
        return 0.0
    lhs = float(np.sum(config.wi[active] / p_eff[active] - 1.0))
    rhs = float((prices[j] - config.cv[j]) * np.sum(config.wi[active] / p_eff[active] ** 2))
    return lhs - rhs


def stackelberg_equilibrium(
    config: SystemConfig,
    algo: AlgorithmConfig | None = None,
    initial_prices: np.ndarray | None = None,
    verbose: bool = False,
    log_every: int = 50,
) -> EquilibriumResult:
    """Tìm điểm cân bằng Stackelberg cho cấu hình `config`.

    Args:
        config: tham số thị trường
        algo: tham số thuật toán (mặc định `AlgorithmConfig()`)
        initial_prices: giá khởi tạo; mặc định c_v + 2.0
        verbose: in tiến trình hội tụ
        log_every: chu kỳ in log khi `verbose=True`

    Returns:
        `EquilibriumResult` chứa p*, ma trận phân bổ x* và lịch sử hội tụ.
    """
    algo = algo or AlgorithmConfig()
    m = config.n_providers

    prices = (
        config.cv + 2.0
        if initial_prices is None
        else np.asarray(initial_prices, dtype=float).copy()
    )
    if prices.shape != (m,):
        raise ValueError(f"initial_prices phải có shape ({m},), nhận được {prices.shape}")

    history = ConvergenceHistory(prices=[prices.copy()])
    converged = False
    iteration = 0
    x_matrix = apply_capacity_constraint(all_consumers_response(prices, config), config.r_max)

    if verbose:
        print("Bắt đầu Backward Induction Stackelberg...")
        print("-" * 60)

    for iteration in range(algo.max_iter):
        prices_old = prices.copy()

        # ── Giai đoạn 1: từng Provider cập nhật giá tối ưu (Gauss–Seidel) ──
        for j in range(m):
            p_new_j = provider_optimal_price(j, prices, config, algo)
            prices[j] = (1.0 - algo.alpha) * prices_old[j] + algo.alpha * p_new_j

        # ── Giai đoạn 2: Consumers phản hồi, rồi áp ràng buộc tài nguyên ──
        x_matrix = apply_capacity_constraint(all_consumers_response(prices, config), config.r_max)

        gap = float(np.linalg.norm(prices - prices_old))
        history.prices.append(prices.copy())
        history.social_welfare.append(social_welfare(prices, x_matrix, config))
        history.provider_profit.append(total_provider_profit(prices, x_matrix, config))
        history.consumer_surplus.append(total_consumer_surplus(prices, x_matrix, config))
        history.resource_util.append(resource_utilization(x_matrix, config))
        history.convergence_gap.append(gap)

        if verbose and (iteration % log_every == 0 or gap < algo.tolerance):
            print(
                f"  Iter {iteration:4d} | Gap={gap:.2e} "
                f"| SW={history.social_welfare[-1]:.4f} "
                f"| Util={history.resource_util[-1] * 100:.1f}% "
                f"| p={prices.round(3)}"
            )

        if gap < algo.tolerance:
            converged = True
            break

    if verbose:
        print("-" * 60)
        if converged:
            print(f"Hội tụ tại vòng lặp {iteration}.")
        else:
            print(
                f"Đạt giới hạn {algo.max_iter} vòng lặp, "
                f"gap cuối = {history.convergence_gap[-1]:.2e}."
            )

    return EquilibriumResult(
        prices=prices,
        allocation=x_matrix,
        history=history,
        converged=converged,
        iterations=iteration + 1,
    )
