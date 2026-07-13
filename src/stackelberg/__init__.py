"""Mô hình Định giá Động & Phân bổ Tài nguyên Tối ưu cho Điện toán Đám mây Phi tập trung.

Triển khai trò chơi Stackelberg phi hợp tác nhiều Leader – nhiều Follower:
Providers (Leaders) đặt giá, Consumers (Followers) chọn lượng tài nguyên thuê.

Ví dụ nhanh:

    >>> from stackelberg import default_config, stackelberg_equilibrium, static_pricing
    >>> config = default_config()
    >>> result = stackelberg_equilibrium(config)
    >>> baseline = static_pricing(config)
    >>> result.social_welfare > baseline.social_welfare
    True
"""

from .baselines import StaticPricingResult, compare_with_static, static_pricing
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
from .equilibrium import (
    ConvergenceHistory,
    EquilibriumResult,
    provider_foc_residual,
    provider_optimal_price,
    stackelberg_equilibrium,
)
from .experiments import (
    SensitivityResult,
    UniquenessResult,
    demand_spike_analysis,
    scalability_analysis,
    sensitivity_analysis,
    uniqueness_analysis,
)
from .gas import DEFAULT_SCENARIOS, GasModel, GasScenario, gas_cost_table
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

__version__ = "1.0.0"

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
    # equilibrium
    "ConvergenceHistory",
    "EquilibriumResult",
    "provider_foc_residual",
    "provider_optimal_price",
    "stackelberg_equilibrium",
    # baselines
    "StaticPricingResult",
    "compare_with_static",
    "static_pricing",
    # experiments
    "SensitivityResult",
    "UniquenessResult",
    "demand_spike_analysis",
    "scalability_analysis",
    "sensitivity_analysis",
    "uniqueness_analysis",
    # gas
    "DEFAULT_SCENARIOS",
    "GasModel",
    "GasScenario",
    "gas_cost_table",
]
