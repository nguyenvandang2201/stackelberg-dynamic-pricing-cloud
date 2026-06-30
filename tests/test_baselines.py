"""Kiểm thử baseline định giá tĩnh và hàm so sánh."""

from __future__ import annotations

import numpy as np
import pytest

from stackelberg import compare_with_static, default_config, static_pricing


@pytest.fixture(scope="module")
def config():
    return default_config()


def test_static_pricing_uses_same_price_everywhere(config):
    result = static_pricing(config, price=2.5)
    np.testing.assert_allclose(result.prices, 2.5)


def test_default_static_price_is_mean_cv_plus_margin(config):
    assert static_pricing(config).prices[0] == pytest.approx(config.cv.mean() + 1.5)


def test_static_pricing_respects_capacity(config):
    result = static_pricing(config, price=0.5)  # giá rất thấp ⇒ cầu bùng nổ
    assert np.all(result.demand_per_provider <= config.r_max + 1e-9)


def test_static_welfare_is_sum_of_components(config):
    result = static_pricing(config)
    assert result.social_welfare == pytest.approx(result.consumer_surplus + result.provider_profit)


def test_high_static_price_kills_demand(config):
    """Giá tĩnh quá cao ⇒ Consumer rút hết, Provider chỉ còn lỗ chi phí cố định."""
    result = static_pricing(config, price=500.0)
    assert result.allocation.sum() == pytest.approx(0.0)
    assert result.provider_profit == pytest.approx(-config.cf.sum())


def test_compare_with_static_percentage():
    assert compare_with_static(130.0, 100.0) == pytest.approx(30.0)


def test_compare_with_static_handles_negative_baseline():
    """Baseline âm vẫn cho tỉ lệ dương khi động tốt hơn (nhờ mẫu số |SW|)."""
    assert compare_with_static(5.0, -10.0) == pytest.approx(150.0)


def test_compare_with_static_rejects_zero_baseline():
    with pytest.raises(ValueError):
        compare_with_static(10.0, 0.0)
