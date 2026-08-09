"""Mô hình toán học của trò chơi Stackelberg (Chương 4 & 5).

Các công thức cốt lõi:

Phản hồi tốt nhất của Consumer (Eq. 5.1, từ điều kiện KKT):
    x_ij*(p) = max(0, w_i / (p_j + λ_i·d_ij) - 1)

Hàm lợi ích Consumer (Eq. 4.2):
    U_c,i = w_i·ln(1 + Σ_j x_ij) - Σ_j p_j·x_ij - Σ_j λ_i·d_ij·x_ij

Hàm lợi ích Provider (Eq. 4.1):
    U_p,j = (p_j - c_v,j)·Σ_i x_ij - c_f,j
"""

from __future__ import annotations

import numpy as np

from .config import SystemConfig

__all__ = [
    "consumer_best_response",
    "consumer_best_response_single_source",
    "all_consumers_response",
    "apply_capacity_constraint",
    "consumer_utility",
    "consumer_utility_separable",
    "provider_utility",
    "total_provider_profit",
    "total_consumer_surplus",
    "social_welfare",
    "resource_utilization",
]


def consumer_best_response(
    prices: np.ndarray,
    wi: float,
    lambda_i: float,
    d_ij: np.ndarray,
) -> np.ndarray:
    """Lượng tài nguyên tối ưu của một Consumer trước vector giá `prices`.

    Giá hiệu dụng của Provider j với Consumer i là p_j + λ_i·d_ij: Consumer trả
    tiền cho tài nguyên và "trả" thêm phần phạt do độ trễ mạng.

    Args:
        prices: vector giá, shape (M,)
        wi: mức sẵn sàng chi trả của Consumer i
        lambda_i: hệ số nhạy cảm độ trễ của Consumer i
        d_ij: độ trễ tới từng Provider, shape (M,)

    Returns:
        Lượng tài nguyên thuê từ mỗi Provider, shape (M,), luôn ≥ 0.
    """
    effective_price = np.asarray(prices, dtype=float) + lambda_i * np.asarray(d_ij, dtype=float)
    return np.maximum(0.0, wi / effective_price - 1.0)


def consumer_best_response_single_source(
    prices: np.ndarray,
    wi: float,
    lambda_i: float,
    d_ij: np.ndarray,
) -> np.ndarray:
    """Phản hồi tối ưu **thật sự** của Eq. 4.2: dồn toàn bộ cầu vào Provider rẻ nhất.

    Với hàm lợi ích w_i·ln(1 + Σ_j x_ij) − Σ_j (p_j + λ_i·d_ij)·x_ij, phần giá trị
    chỉ phụ thuộc *tổng* lượng thuê, nên nghiệm KKT là mua hết từ Provider có giá
    hiệu dụng nhỏ nhất:

        j* = argmin_j (p_j + λ_i·d_ij),   x_ij* = max(0, w_i / p_eff,j* − 1) tại j*

    Hàm này KHÔNG được dùng trong pipeline chính (pipeline tái lập đúng Eq. 5.1 của
    nghiên cứu). Nó có ở đây để so sánh định lượng — xem `docs/LIMITATIONS.md`.
    """
    effective_price = np.asarray(prices, dtype=float) + lambda_i * np.asarray(d_ij, dtype=float)
    x = np.zeros_like(effective_price)
    j_best = int(np.argmin(effective_price))
    x[j_best] = max(0.0, wi / effective_price[j_best] - 1.0)
    return x


def all_consumers_response(prices: np.ndarray, config: SystemConfig) -> np.ndarray:
    """Ma trận phản hồi của toàn bộ N Consumers (dạng vector hoá).

    Returns:
        X: shape (N, M), X[i, j] là lượng tài nguyên Consumer i thuê từ Provider j.
    """
    prices = np.asarray(prices, dtype=float)
    # (N, M) = (1, M) + (N, 1) * (N, M)
    effective_price = prices[None, :] + config.lambda_i[:, None] * config.d_ij
    return np.maximum(0.0, config.wi[:, None] / effective_price - 1.0)


def apply_capacity_constraint(x_matrix: np.ndarray, r_max: np.ndarray) -> np.ndarray:
    """Chia tỉ lệ (rationing) khi tổng cầu tại một Provider vượt tài nguyên khả dụng.

    Nếu Σ_i x_ij > R_max,j thì toàn bộ cột j được nhân với R_max,j / Σ_i x_ij,
    tức mọi Consumer bị cắt theo cùng một tỉ lệ.
    """
    x_out = np.asarray(x_matrix, dtype=float).copy()
    demand = x_out.sum(axis=0)
    over = demand > r_max
    if np.any(over):
        # np.divide với where= tránh chia cho 0 ở các cột không vượt ngưỡng.
        scale = np.ones_like(demand)
        np.divide(r_max, demand, out=scale, where=over)
        x_out *= scale[None, :]
    return x_out


def consumer_utility(
    x_row: np.ndarray,
    wi: float,
    lambda_i: float,
    d_ij_row: np.ndarray,
    prices: np.ndarray,
) -> float:
    """U_c,i = w_i·ln(1 + Σ x_ij) - Σ p_j·x_ij - λ_i·Σ d_ij·x_ij."""
    x_row = np.asarray(x_row, dtype=float)
    value = wi * np.log1p(x_row.sum())
    payment = float(np.dot(prices, x_row))
    latency_penalty = lambda_i * float(np.dot(d_ij_row, x_row))
    return float(value - payment - latency_penalty)


def consumer_utility_separable(
    x_row: np.ndarray,
    wi: float,
    lambda_i: float,
    d_ij_row: np.ndarray,
    prices: np.ndarray,
) -> float:
    """Dạng lợi ích *tách được* mà Eq. 5.1 thực sự tối đa hoá:

        Σ_j [ w_i·ln(1 + x_ij) − (p_j + λ_i·d_ij)·x_ij ]

    Khác Eq. 4.2 ở chỗ log lấy trên *từng* x_ij thay vì trên tổng Σ_j x_ij. Dùng
    để kiểm chứng: best response `consumer_best_response` là nghiệm tối ưu của
    dạng này, không phải của Eq. 4.2 (xem `docs/LIMITATIONS.md`).
    """
    x_row = np.asarray(x_row, dtype=float)
    effective_price = np.asarray(prices, dtype=float) + lambda_i * np.asarray(d_ij_row, dtype=float)
    return float(np.sum(wi * np.log1p(x_row) - effective_price * x_row))


def provider_utility(
    j: int,
    prices: np.ndarray,
    x_matrix: np.ndarray,
    cv_j: float,
    cf_j: float,
) -> float:
    """U_p,j = (p_j - c_v,j)·Σ_i x_ij - c_f,j."""
    sold = float(np.asarray(x_matrix)[:, j].sum())
    return float((prices[j] - cv_j) * sold - cf_j)


def total_provider_profit(
    prices: np.ndarray,
    x_matrix: np.ndarray,
    config: SystemConfig,
) -> float:
    """Tổng lợi nhuận của toàn bộ Providers: Σ_j U_p,j."""
    sold = np.asarray(x_matrix, dtype=float).sum(axis=0)
    return float(np.sum((np.asarray(prices, dtype=float) - config.cv) * sold - config.cf))


def total_consumer_surplus(
    prices: np.ndarray,
    x_matrix: np.ndarray,
    config: SystemConfig,
) -> float:
    """Tổng thặng dư của toàn bộ Consumers: Σ_i U_c,i."""
    x_matrix = np.asarray(x_matrix, dtype=float)
    value = config.wi * np.log1p(x_matrix.sum(axis=1))
    payment = x_matrix @ np.asarray(prices, dtype=float)
    latency_penalty = config.lambda_i * np.sum(config.d_ij * x_matrix, axis=1)
    return float(np.sum(value - payment - latency_penalty))


def social_welfare(
    prices: np.ndarray,
    x_matrix: np.ndarray,
    config: SystemConfig,
) -> float:
    """Lợi ích xã hội SW = Σ_i U_c,i + Σ_j U_p,j."""
    return total_consumer_surplus(prices, x_matrix, config) + total_provider_profit(
        prices, x_matrix, config
    )


def resource_utilization(x_matrix: np.ndarray, config: SystemConfig) -> float:
    """Tỉ lệ sử dụng tài nguyên toàn hệ thống: Σ x_ij / Σ R_max,j (trong [0, 1])."""
    return float(np.asarray(x_matrix, dtype=float).sum() / config.r_max.sum())
