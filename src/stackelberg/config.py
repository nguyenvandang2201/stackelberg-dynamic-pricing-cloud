"""Cấu hình tham số hệ thống và thuật toán.

Tham số mặc định trùng khớp với notebook mô phỏng (Chương 3 & 4 của nghiên cứu):
- M Providers (Leaders): nút biên có tài nguyên nhàn rỗi
- N Consumers (Followers): dApps / người dùng có nhu cầu điện toán
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

DEFAULT_SEED = 42


def _rng(seed: int) -> np.random.RandomState:
    """RNG kiểu cũ (`RandomState`) để tái lập chính xác số liệu của notebook.

    Notebook dùng `np.random.seed(42)` + `np.random.uniform(...)`; `RandomState`
    sinh đúng cùng dãy số đó, còn `default_rng` thì không.
    """
    return np.random.RandomState(seed)


@dataclass
class SystemConfig:
    """Tham số thị trường: chi phí Provider và đặc tính Consumer.

    Attributes:
        cv: chi phí biến đổi biên c_{v,j} ($/đơn vị tài nguyên), shape (M,)
        cf: chi phí cố định c_{f,j} ($/chu kỳ, khấu hao phần cứng), shape (M,)
        r_max: tài nguyên tối đa Provider j cung cấp được, shape (M,)
        wi: mức sẵn sàng chi trả w_i của Consumer i, shape (N,)
        lambda_i: hệ số nhạy cảm độ trễ λ_i, shape (N,)
        d_ij: ma trận độ trễ mạng d_ij (ms), shape (N, M)
    """

    cv: np.ndarray
    cf: np.ndarray
    r_max: np.ndarray
    wi: np.ndarray
    lambda_i: np.ndarray
    d_ij: np.ndarray

    def __post_init__(self) -> None:
        self.cv = np.asarray(self.cv, dtype=float)
        self.cf = np.asarray(self.cf, dtype=float)
        self.r_max = np.asarray(self.r_max, dtype=float)
        self.wi = np.asarray(self.wi, dtype=float)
        self.lambda_i = np.asarray(self.lambda_i, dtype=float)
        self.d_ij = np.asarray(self.d_ij, dtype=float)
        self._validate()

    def _validate(self) -> None:
        if not (self.cv.shape == self.cf.shape == self.r_max.shape):
            raise ValueError("cv, cf, r_max phải cùng shape (M,)")
        if self.wi.shape != self.lambda_i.shape:
            raise ValueError("wi và lambda_i phải cùng shape (N,)")
        if self.d_ij.shape != (self.n_consumers, self.n_providers):
            raise ValueError(
                f"d_ij phải có shape (N, M) = ({self.n_consumers}, {self.n_providers}), "
                f"nhận được {self.d_ij.shape}"
            )
        if np.any(self.cv < 0) or np.any(self.cf < 0):
            raise ValueError("Chi phí không được âm")
        if np.any(self.r_max <= 0):
            raise ValueError("Tài nguyên tối đa phải dương")

    @property
    def n_providers(self) -> int:
        """Số Providers M (Leaders)."""
        return int(self.cv.size)

    @property
    def n_consumers(self) -> int:
        """Số Consumers N (Followers)."""
        return int(self.wi.size)

    @property
    def static_price(self) -> float:
        """Giá tĩnh cơ sở dùng làm baseline so sánh: mean(cv) + 1.5."""
        return float(self.cv.mean() + 1.5)


@dataclass
class AlgorithmConfig:
    """Tham số của thuật toán tìm điểm cân bằng.

    Attributes:
        max_iter: số vòng lặp tối đa
        tolerance: ngưỡng hội tụ ε cho ||Δp||
        alpha: hệ số giảm xóc (damping) đảm bảo ổn định
        price_search_span: bề rộng khoảng tìm giá quanh cv khi giải FOC
    """

    max_iter: int = 500
    tolerance: float = 1e-6
    alpha: float = 0.3
    price_search_span: float = 20.0

    def __post_init__(self) -> None:
        if self.max_iter < 1:
            raise ValueError("max_iter phải ≥ 1")
        if not 0.0 < self.alpha <= 1.0:
            raise ValueError("alpha phải nằm trong (0, 1]")
        if self.tolerance <= 0:
            raise ValueError("tolerance phải dương")


def default_config(seed: int = DEFAULT_SEED) -> SystemConfig:
    """Cấu hình cơ sở của nghiên cứu: M = 5 Providers, N = 12 Consumers."""
    rng = _rng(seed)
    return SystemConfig(
        cv=np.array([0.80, 1.00, 0.90, 1.10, 0.85]),
        cf=np.array([2.00, 3.00, 2.50, 3.50, 2.20]),
        r_max=np.array([20.0, 25.0, 22.0, 18.0, 24.0]),
        wi=rng.uniform(5.0, 15.0, 12),
        lambda_i=rng.uniform(0.05, 0.20, 12),
        d_ij=rng.uniform(5.0, 50.0, (12, 5)),
    )


def random_config(
    n_providers: int,
    n_consumers: int,
    seed: int = DEFAULT_SEED,
) -> SystemConfig:
    """Sinh cấu hình ngẫu nhiên với quy mô cho trước (dùng cho scalability)."""
    rng = _rng(seed)
    return SystemConfig(
        cv=rng.uniform(0.7, 1.2, n_providers),
        cf=rng.uniform(2.0, 4.0, n_providers),
        r_max=rng.uniform(15.0, 30.0, n_providers),
        wi=rng.uniform(5.0, 15.0, n_consumers),
        lambda_i=rng.uniform(0.05, 0.20, n_consumers),
        d_ij=rng.uniform(5.0, 50.0, (n_consumers, n_providers)),
    )


def uniform_config(
    base: SystemConfig,
    wi_value: float,
    lambda_value: float,
) -> SystemConfig:
    """Bản sao của `base` với mọi Consumer có cùng WTP và cùng độ nhạy độ trễ.

    Dùng cho phân tích độ nhạy (sensitivity heatmap): quét w_i × λ_i trên lưới.
    """
    n = base.n_consumers
    return SystemConfig(
        cv=base.cv.copy(),
        cf=base.cf.copy(),
        r_max=base.r_max.copy(),
        wi=np.full(n, float(wi_value)),
        lambda_i=np.full(n, float(lambda_value)),
        d_ij=base.d_ij.copy(),
    )


def scaled_demand(base: SystemConfig, spike_factor: float) -> SystemConfig:
    """Bản sao của `base` với WTP nhân `spike_factor` (mô phỏng cầu đột biến)."""
    return SystemConfig(
        cv=base.cv.copy(),
        cf=base.cf.copy(),
        r_max=base.r_max.copy(),
        wi=base.wi * float(spike_factor),
        lambda_i=base.lambda_i.copy(),
        d_ij=base.d_ij.copy(),
    )


# Bảng màu dùng thống nhất cho toàn bộ hình vẽ trong nghiên cứu.
COLORS: tuple[str, ...] = (
    "#2196F3",
    "#F44336",
    "#4CAF50",
    "#FF9800",
    "#9C27B0",
    "#00BCD4",
)
