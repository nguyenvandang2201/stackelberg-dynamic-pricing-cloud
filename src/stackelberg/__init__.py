"""Mô hình Định giá Động & Phân bổ Tài nguyên Tối ưu cho Điện toán Đám mây Phi tập trung.

Triển khai trò chơi Stackelberg phi hợp tác nhiều Leader – nhiều Follower:
Providers (Leaders) đặt giá, Consumers (Followers) chọn lượng tài nguyên thuê.
"""

from .config import (
    COLORS,
    DEFAULT_SEED,
    AlgorithmConfig,
    SystemConfig,
    default_config,
    random_config,
    scaled_demand,
    uniform_config,
)

__version__ = "0.1.0"

__all__ = [
    "__version__",
    "COLORS",
    "DEFAULT_SEED",
    "AlgorithmConfig",
    "SystemConfig",
    "default_config",
    "random_config",
    "scaled_demand",
    "uniform_config",
]
