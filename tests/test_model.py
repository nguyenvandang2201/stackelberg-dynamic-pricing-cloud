"""Kiểm thử mô hình toán học: best response, hàm lợi ích, ràng buộc tài nguyên."""

from __future__ import annotations

import numpy as np
import pytest

from stackelberg import (
    SystemConfig,
    all_consumers_response,
    apply_capacity_constraint,
    consumer_best_response,
    consumer_utility,
    default_config,
    provider_utility,
    resource_utilization,
    social_welfare,
    total_consumer_surplus,
    total_provider_profit,
)


@pytest.fixture
def config() -> SystemConfig:
    return default_config()


def test_best_response_matches_closed_form():
    prices = np.array([2.0, 3.0])
    d_ij = np.array([10.0, 20.0])
    wi, lam = 10.0, 0.1

    expected = np.array([10.0 / (2.0 + 1.0) - 1.0, 10.0 / (3.0 + 2.0) - 1.0])
    np.testing.assert_allclose(consumer_best_response(prices, wi, lam, d_ij), expected)


def test_best_response_is_non_negative():
    """Khi giá hiệu dụng vượt WTP, Consumer rút khỏi thị trường (x = 0, không âm)."""
    x = consumer_best_response(
        np.array([50.0, 80.0]), wi=5.0, lambda_i=0.2, d_ij=np.array([30.0, 40.0])
    )
    assert np.all(x == 0.0)


def test_demand_decreases_with_price(config: SystemConfig):
    low = all_consumers_response(config.cv + 1.0, config).sum()
    high = all_consumers_response(config.cv + 5.0, config).sum()
    assert low > high


def test_demand_decreases_with_latency_sensitivity(config: SystemConfig):
    """λ_i lớn hơn ⇒ giá hiệu dụng cao hơn ⇒ cầu thấp hơn."""
    prices = config.cv + 2.0
    base = all_consumers_response(prices, config).sum()
    sensitive = SystemConfig(
        cv=config.cv,
        cf=config.cf,
        r_max=config.r_max,
        wi=config.wi,
        lambda_i=config.lambda_i * 3.0,
        d_ij=config.d_ij,
    )
    assert all_consumers_response(prices, sensitive).sum() < base


def test_vectorised_response_matches_per_consumer_loop(config: SystemConfig):
    """Bản vector hoá phải cho đúng kết quả như vòng lặp từng Consumer."""
    prices = config.cv + 2.0
    expected = np.vstack(
        [
            consumer_best_response(prices, config.wi[i], config.lambda_i[i], config.d_ij[i])
            for i in range(config.n_consumers)
        ]
    )
    np.testing.assert_allclose(all_consumers_response(prices, config), expected)


def test_capacity_constraint_caps_demand_exactly():
    x = np.array([[10.0, 1.0], [10.0, 1.0]])
    r_max = np.array([5.0, 100.0])
    capped = apply_capacity_constraint(x, r_max)

    assert capped[:, 0].sum() == pytest.approx(5.0)  # cột vượt ngưỡng bị cắt đúng R_max
    np.testing.assert_allclose(capped[:, 1], x[:, 1])  # cột chưa vượt giữ nguyên


def test_capacity_constraint_rations_proportionally():
    """Cắt theo tỉ lệ: mọi Consumer mất cùng một phần trăm phân bổ."""
    x = np.array([[8.0], [2.0]])
    capped = apply_capacity_constraint(x, np.array([5.0]))
    np.testing.assert_allclose(capped[:, 0], [4.0, 1.0])


def test_capacity_constraint_does_not_mutate_input():
    x = np.array([[10.0]])
    apply_capacity_constraint(x, np.array([1.0]))
    assert x[0, 0] == 10.0


def test_aggregate_surplus_matches_sum_over_consumers(config: SystemConfig):
    prices = config.cv + 2.0
    x = all_consumers_response(prices, config)
    expected = sum(
        consumer_utility(x[i], config.wi[i], config.lambda_i[i], config.d_ij[i], prices)
        for i in range(config.n_consumers)
    )
    assert total_consumer_surplus(prices, x, config) == pytest.approx(expected)


def test_aggregate_profit_matches_sum_over_providers(config: SystemConfig):
    prices = config.cv + 2.0
    x = all_consumers_response(prices, config)
    expected = sum(
        provider_utility(j, prices, x, config.cv[j], config.cf[j])
        for j in range(config.n_providers)
    )
    assert total_provider_profit(prices, x, config) == pytest.approx(expected)


def test_social_welfare_is_sum_of_both_sides(config: SystemConfig):
    prices = config.cv + 2.0
    x = all_consumers_response(prices, config)
    assert social_welfare(prices, x, config) == pytest.approx(
        total_consumer_surplus(prices, x, config) + total_provider_profit(prices, x, config)
    )


def test_provider_profit_at_marginal_cost_is_minus_fixed_cost(config: SystemConfig):
    """Bán đúng giá c_v thì Provider chỉ lỗ đúng phần chi phí cố định c_f."""
    x = all_consumers_response(config.cv, config)
    assert total_provider_profit(config.cv, x, config) == pytest.approx(-config.cf.sum())


def test_resource_utilization_in_unit_range(config: SystemConfig):
    x = apply_capacity_constraint(all_consumers_response(config.cv + 2.0, config), config.r_max)
    util = resource_utilization(x, config)
    assert 0.0 <= util <= 1.0


def test_config_rejects_mismatched_latency_matrix():
    with pytest.raises(ValueError, match="d_ij"):
        SystemConfig(
            cv=np.ones(3),
            cf=np.ones(3),
            r_max=np.ones(3) * 10,
            wi=np.ones(4) * 10,
            lambda_i=np.ones(4) * 0.1,
            d_ij=np.ones((4, 2)),  # phải là (4, 3)
        )


def test_default_config_shapes():
    config = default_config()
    assert config.n_providers == 5
    assert config.n_consumers == 12
    assert config.d_ij.shape == (12, 5)


def test_default_config_is_reproducible():
    np.testing.assert_allclose(default_config().wi, default_config().wi)
