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


def test_social_welfare_independent_of_prices_given_allocation(config: SystemConfig):
    """Giá triệt tiêu trong SW: mọi khoản Consumer trả đều là thu của Provider.

        SW = Σ w_i·ln(1 + x_i) − Σ λ_i·d_ij·x_ij − Σ c_v,j·x_ij − Σ c_f,j

    Hệ quả: so sánh SW giữa hai cơ chế định giá thực chất là so sánh *phân bổ*,
    không phải so sánh mức giá.
    """
    x = all_consumers_response(config.cv + 2.0, config)
    sw_low = social_welfare(config.cv + 2.0, x, config)
    sw_high = social_welfare(config.cv + 7.0, x, config)
    assert sw_low == pytest.approx(sw_high)

    gross = np.sum(config.wi * np.log1p(x.sum(axis=1)))
    latency = np.sum(config.lambda_i[:, None] * config.d_ij * x)
    variable = np.sum(config.cv[None, :] * x)
    assert sw_low == pytest.approx(gross - latency - variable - config.cf.sum())


def test_paper_best_response_optimises_separable_utility(config: SystemConfig):
    """Eq. 5.1 là nghiệm tối ưu của dạng lợi ích *tách được*, không phải Eq. 4.2.

    Kiểm bằng cách nhiễu từng thành phần x_ij quanh best response: mọi nhiễu đều
    làm giảm `consumer_utility_separable`.
    """
    from stackelberg.model import consumer_utility_separable

    prices = config.cv + 2.0
    i = 1
    x_star = consumer_best_response(prices, config.wi[i], config.lambda_i[i], config.d_ij[i])
    base = consumer_utility_separable(
        x_star, config.wi[i], config.lambda_i[i], config.d_ij[i], prices
    )
    for j in range(config.n_providers):
        for delta in (-0.2, 0.2):
            perturbed = x_star.copy()
            perturbed[j] = max(0.0, perturbed[j] + delta)
            value = consumer_utility_separable(
                perturbed, config.wi[i], config.lambda_i[i], config.d_ij[i], prices
            )
            assert value <= base + 1e-9


def test_paper_best_response_is_dominated_under_eq42(config: SystemConfig):
    """Dưới Eq. 4.2, mua từ Provider rẻ nhất tốt hơn hẳn best response của Eq. 5.1.

    Ghim lại hệ quả trực tiếp của mâu thuẫn Eq. 4.2 ↔ Eq. 5.1: thặng dư Consumer
    tại điểm cân bằng bị âm. Xem `docs/LIMITATIONS.md`.
    """
    from stackelberg.model import consumer_best_response_single_source

    prices = config.cv + 2.5
    i = 1
    args = (config.wi[i], config.lambda_i[i], config.d_ij[i])
    x_paper = consumer_best_response(prices, *args)
    x_single = consumer_best_response_single_source(prices, *args)

    u_paper = consumer_utility(x_paper, *args, prices)
    u_single = consumer_utility(x_single, *args, prices)
    assert u_single > u_paper
    assert u_paper < 0.0  # tham gia thị trường theo Eq. 5.1 lại lỗ so với không mua gì


def test_single_source_response_buys_from_cheapest_provider_only():
    from stackelberg.model import consumer_best_response_single_source

    prices = np.array([5.0, 2.0, 9.0])
    x = consumer_best_response_single_source(prices, wi=10.0, lambda_i=0.0, d_ij=np.zeros(3))
    assert np.count_nonzero(x) == 1
    assert x[1] == pytest.approx(10.0 / 2.0 - 1.0)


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
