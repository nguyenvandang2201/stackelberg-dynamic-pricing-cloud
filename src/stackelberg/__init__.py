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
from .model import (
    all_consumers_response,
    apply_capacity_constraint,
    consumer_best_response,
    consumer_utility,
    provider_utility,
    resource_utilization,
    social_welfare,
    total_consumer_surplus,
    total_provider_profit,
)

__version__ = "0.1.0"

__all__ = [
    "__version__",
    # config
    "COLORS",
    "DEFAULT_SEED",
    "AlgorithmConfig",
    "SystemConfig",
    "default_config",
    "random_config",
    "scaled_demand",
    "uniform_config",
    # model
    "all_consumers_response",
    "apply_capacity_constraint",
    "consumer_best_response",
    "consumer_utility",
    "provider_utility",
    "resource_utilization",
    "social_welfare",
    "total_consumer_surplus",
    "total_provider_profit",
]
