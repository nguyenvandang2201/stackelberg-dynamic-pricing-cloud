"""Baseline định giá tĩnh để so sánh với định giá động Stackelberg.

Trong baseline này mọi Provider áp cùng một mức giá cố định, không phản ứng với
cầu. Consumer vẫn tối ưu phản hồi của mình, nên chênh lệch kết quả phản ánh
đúng phần giá trị do *cơ chế định giá động* tạo ra.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .config import SystemConfig
from .model import (
    all_consumers_response,
    apply_capacity_constraint,
    resource_utilization,
    social_welfare,
    total_consumer_surplus,
    total_provider_profit,
)

__all__ = ["StaticPricingResult", "static_pricing", "compare_with_static"]


@dataclass
class StaticPricingResult:
    """Kết quả mô phỏng định giá tĩnh."""

    prices: np.ndarray
    allocation: np.ndarray
    social_welfare: float
    provider_profit: float
    consumer_surplus: float
    resource_util: float

    @property
    def demand_per_provider(self) -> np.ndarray:
        return self.allocation.sum(axis=0)


def static_pricing(
    config: SystemConfig,
    price: float | None = None,
) -> StaticPricingResult:
    """Mô phỏng định giá tĩnh với mức giá `price` áp cho mọi Provider.

    Args:
        config: tham số thị trường
        price: giá tĩnh; mặc định dùng `config.static_price` = mean(c_v) + 1.5
    """
    price = config.static_price if price is None else float(price)
    prices = np.full(config.n_providers, price)
    x_matrix = apply_capacity_constraint(all_consumers_response(prices, config), config.r_max)
    return StaticPricingResult(
        prices=prices,
        allocation=x_matrix,
        social_welfare=social_welfare(prices, x_matrix, config),
        provider_profit=total_provider_profit(prices, x_matrix, config),
        consumer_surplus=total_consumer_surplus(prices, x_matrix, config),
        resource_util=resource_utilization(x_matrix, config),
    )


def compare_with_static(
    dynamic_social_welfare: float,
    static_social_welfare: float,
) -> float:
    """Phần trăm cải thiện lợi ích xã hội của định giá động so với định giá tĩnh.

    Dùng |SW_tĩnh| ở mẫu số để công thức vẫn có nghĩa khi SW baseline âm (điều
    có thể xảy ra khi giá tĩnh cao làm cầu sụp, còn chi phí cố định c_f vẫn phải trả).
    """
    if static_social_welfare == 0.0:
        raise ValueError("SW của baseline bằng 0, không tính được tỉ lệ cải thiện")
    return (dynamic_social_welfare - static_social_welfare) / abs(static_social_welfare) * 100.0
