"""Kiểm thử thuật toán tìm điểm cân bằng Stackelberg."""

from __future__ import annotations

import numpy as np
import pytest

from stackelberg import (
    AlgorithmConfig,
    SystemConfig,
    default_config,
    provider_optimal_price,
    stackelberg_equilibrium,
)
from stackelberg.equilibrium import provider_foc_residual


@pytest.fixture(scope="module")
def config() -> SystemConfig:
    return default_config()


@pytest.fixture(scope="module")
def result(config: SystemConfig):
    return stackelberg_equilibrium(config)


def test_algorithm_converges(result):
    assert result.converged
    assert result.iterations < 500


def test_convergence_gap_reaches_tolerance(result):
    assert result.history.convergence_gap[-1] < AlgorithmConfig().tolerance


def test_convergence_gap_shrinks(result):
    """Gap cuối phải nhỏ hơn gap đầu nhiều bậc độ lớn."""
    gaps = result.history.convergence_gap
    assert gaps[-1] < gaps[0] / 1000


def test_equilibrium_price_above_marginal_cost(result, config: SystemConfig):
    """Không Provider nào bán dưới chi phí biến đổi biên tại điểm cân bằng."""
    assert np.all(result.prices > config.cv)


def test_equilibrium_respects_capacity(result, config: SystemConfig):
    assert np.all(result.demand_per_provider <= config.r_max + 1e-9)


def test_equilibrium_beats_static_baseline(result, config: SystemConfig):
    from stackelberg import static_pricing

    assert result.social_welfare > static_pricing(config).social_welfare


def test_history_lengths_are_consistent(result):
    n = len(result.history)
    assert n == len(result.history.social_welfare) == len(result.history.resource_util)
    assert len(result.history.prices) == n + 1  # gồm cả giá khởi tạo


def test_price_matrix_shape(result, config: SystemConfig):
    assert result.history.price_matrix.shape == (len(result.history), config.n_providers)


def test_unilateral_deviation_does_not_help(result, config: SystemConfig):
    """Định nghĩa cân bằng Nash ở tầng Leader: lệch giá đơn phương không tăng lợi nhuận.

    Kiểm tra trên từng Provider với biên độ lệch ±5%, cho phép sai số nhỏ do
    nghiệm số và damping.
    """
    from stackelberg.model import (
        all_consumers_response,
        apply_capacity_constraint,
        provider_utility,
    )

    def profit(prices: np.ndarray, j: int) -> float:
        x = apply_capacity_constraint(all_consumers_response(prices, config), config.r_max)
        return provider_utility(j, prices, x, config.cv[j], config.cf[j])

    for j in range(config.n_providers):
        base = profit(result.prices, j)
        for factor in (0.95, 1.05):
            deviated = result.prices.copy()
            deviated[j] *= factor
            assert profit(deviated, j) <= base + 1e-3


def test_foc_residual_small_for_interior_providers(result, config: SystemConfig):
    """Provider chưa chạm ràng buộc R_max phải gần thoả FOC (Eq. 5.3)."""
    interior = result.demand_per_provider < config.r_max * 0.999
    assert interior.any(), "cần ít nhất một Provider có nghiệm nội để kiểm tra FOC"
    for j in np.flatnonzero(interior):
        assert abs(provider_foc_residual(int(j), result.prices, config)) < 0.05


def test_optimal_price_stays_below_choke_price(config: SystemConfig):
    """Giá tối ưu không bao giờ vượt choke price — nơi cầu bằng 0 và lợi nhuận phẳng."""
    from stackelberg.equilibrium import choke_price

    prices = config.cv + 2.0
    for j in range(config.n_providers):
        assert provider_optimal_price(j, prices, config) <= choke_price(j, config) + 1e-6


def test_low_wtp_does_not_produce_spurious_high_price():
    """Hồi quy: WTP thấp từng khiến bộ tối ưu dừng trên vùng phẳng cầu-bằng-0.

    Với w_i = 6 và λ_i·d_ij ≤ 2.5, không ai mua khi p > 6; giá tối ưu phải nằm
    trong vùng còn cầu, không phải sát biên trên của khoảng tìm kiếm (~cv + 20).
    """
    from stackelberg import uniform_config

    config = uniform_config(default_config(), wi_value=6.0, lambda_value=0.05)
    result = stackelberg_equilibrium(config)
    assert np.all(result.prices < 6.0)
    assert result.allocation.sum() > 0.0


def test_equilibrium_price_increases_with_wtp():
    """Cầu mạnh hơn (WTP cao hơn) phải cho giá cân bằng cao hơn."""
    from stackelberg import uniform_config

    base = default_config()
    low = stackelberg_equilibrium(uniform_config(base, 6.0, 0.05))
    high = stackelberg_equilibrium(uniform_config(base, 16.0, 0.05))
    assert high.prices.mean() > low.prices.mean()


def test_provider_optimal_price_maximises_own_profit(config: SystemConfig):
    from stackelberg.model import all_consumers_response, provider_utility

    prices = config.cv + 2.0
    j = 0
    p_opt = provider_optimal_price(j, prices, config)

    def profit(pj: float) -> float:
        trial = prices.copy()
        trial[j] = pj
        x = all_consumers_response(trial, config)
        return provider_utility(j, trial, x, config.cv[j], config.cf[j])

    best = profit(p_opt)
    for pj in np.linspace(config.cv[j] + 0.05, config.cv[j] + 15.0, 60):
        assert profit(pj) <= best + 1e-6


def test_equilibrium_independent_of_initial_prices(config: SystemConfig):
    """Hai điểm khởi tạo rất khác nhau vẫn về cùng một p*."""
    algo = AlgorithmConfig(max_iter=400, tolerance=1e-6)
    low = stackelberg_equilibrium(config, algo, initial_prices=config.cv + 0.5)
    high = stackelberg_equilibrium(config, algo, initial_prices=config.cv + 9.0)
    np.testing.assert_allclose(low.prices, high.prices, rtol=1e-3)


def test_rejects_wrong_initial_price_shape(config: SystemConfig):
    with pytest.raises(ValueError, match="initial_prices"):
        stackelberg_equilibrium(config, initial_prices=np.ones(config.n_providers + 1))


def test_reports_non_convergence_without_raising(config: SystemConfig):
    result = stackelberg_equilibrium(config, AlgorithmConfig(max_iter=2))
    assert not result.converged
    assert result.iterations == 2


def test_algorithm_config_validates_alpha():
    with pytest.raises(ValueError, match="alpha"):
        AlgorithmConfig(alpha=1.5)


def test_higher_demand_raises_equilibrium_prices(config: SystemConfig):
    """Cầu tăng (WTP cao hơn) đẩy giá cân bằng lên — cơ chế định giá động."""
    from stackelberg import scaled_demand

    base = stackelberg_equilibrium(config)
    spiked = stackelberg_equilibrium(scaled_demand(config, 2.0))
    assert spiked.prices.mean() > base.prices.mean()
