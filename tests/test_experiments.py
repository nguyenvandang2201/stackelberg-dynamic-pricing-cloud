"""Kiểm thử các thí nghiệm kiểm chứng tuyên bố của nghiên cứu.

Các thí nghiệm này chạy thuật toán nhiều lần nên được thu nhỏ quy mô (ít kịch
bản, ít vòng lặp) để bộ test vẫn nhanh, đồng thời vẫn kiểm được đúng tính chất.
"""

from __future__ import annotations

import numpy as np
import pytest

from stackelberg import (
    AlgorithmConfig,
    default_config,
    demand_spike_analysis,
    scalability_analysis,
    sensitivity_analysis,
    static_pricing,
    uniqueness_analysis,
)


@pytest.fixture(scope="module")
def config():
    return default_config()


@pytest.fixture(scope="module")
def spike_df(config):
    return demand_spike_analysis(config, spike_factors=(1.0, 2.0, 3.0))


def test_spike_table_shape(spike_df):
    assert len(spike_df) == 3
    assert {"spike", "price_dynamic", "sw_gain_pct", "util_dynamic"} <= set(spike_df.columns)


def test_dynamic_price_rises_with_demand(spike_df):
    assert spike_df["price_dynamic"].is_monotonic_increasing


def test_static_price_stays_flat_under_spike(spike_df):
    """Baseline "tĩnh" đúng nghĩa: không phản ứng với cầu."""
    assert spike_df["price_static"].nunique() == 1


def test_dynamic_beats_static_at_base_demand(spike_df):
    """Ở mức cầu gốc, định giá động cải thiện SW rất lớn (notebook: +99.1%)."""
    assert spike_df.loc[spike_df["spike"] == 1.0, "sw_gain_pct"].iloc[0] > 30.0


def test_static_catches_up_when_capacity_saturates(spike_df):
    """Ghi nhận điểm giao: khi cầu ×3.0, lợi thế SW của định giá động biến mất.

    Nguyên nhân: SW không phụ thuộc giá khi đã biết phân bổ (xem
    `test_social_welfare_independent_of_prices_given_allocation`), nên so sánh
    SW thực chất là so sánh *hiệu quả phân bổ*. Ở cầu cao, giá tĩnh thấp làm
    tài nguyên được dùng cạn (100%), còn markup của Stackelberg lại kìm cầu
    xuống ~96%. Chi tiết trong `docs/LIMITATIONS.md`.
    """
    gain_at_peak = spike_df.loc[spike_df["spike"] == 3.0, "sw_gain_pct"].iloc[0]
    assert gain_at_peak < 10.0


def test_utilization_rises_with_demand(spike_df):
    assert spike_df["util_dynamic"].is_monotonic_increasing
    assert spike_df["util_dynamic"].max() <= 100.0 + 1e-9


def test_utilization_reaches_target_band_only_under_high_demand(spike_df):
    """Vùng 85–92% mà nghiên cứu nêu chỉ đạt được ở chế độ cầu cao, không phải cầu gốc."""
    assert spike_df.loc[spike_df["spike"] == 1.0, "util_dynamic"].iloc[0] < 60.0
    assert spike_df.loc[spike_df["spike"] == 3.0, "util_dynamic"].iloc[0] > 85.0


def test_uniqueness_all_trials_agree(config):
    result = uniqueness_analysis(config, n_trials=6)
    assert result.equilibria.shape == (6, config.n_providers)
    assert result.is_unique()
    assert result.max_cv_percent < 1.0


def test_uniqueness_welfare_spread_is_negligible(config):
    result = uniqueness_analysis(config, n_trials=6)
    spread = result.social_welfares.max() - result.social_welfares.min()
    assert spread < 1e-2


def test_scalability_table_covers_requested_sizes():
    df = scalability_analysis(provider_counts=(2, 4), n_consumers=8)
    assert list(df["M"]) == [2, 4]
    assert df["converged"].all()


def test_scalability_runtime_is_positive():
    df = scalability_analysis(provider_counts=(2, 4), n_consumers=8)
    assert (df["runtime_s"] > 0).all()


def test_welfare_gain_needs_enough_competition():
    """Lợi thế SW của định giá động phụ thuộc mức độ cạnh tranh giữa các Provider.

    Với M = 2, markup độc quyền nhóm kìm cầu xuống dưới mức phân bổ của giá tĩnh
    nên SW còn thấp hơn baseline; từ M = 4 trở lên cạnh tranh kéo giá về gần chi
    phí và lợi thế xuất hiện rõ. Xem `docs/LIMITATIONS.md`.
    """
    df = scalability_analysis(provider_counts=(2, 4), n_consumers=8)
    duopoly = df.loc[df["M"] == 2, "sw_gain_pct"].iloc[0]
    competitive = df.loc[df["M"] == 4, "sw_gain_pct"].iloc[0]
    assert duopoly < competitive
    assert competitive > 0.0


def test_sensitivity_grid_shape(config):
    result = sensitivity_analysis(
        config,
        wi_values=np.array([6.0, 12.0]),
        lambda_values=np.array([0.05, 0.20]),
        algo=AlgorithmConfig(max_iter=100),
    )
    assert result.price_map.shape == (2, 2)
    assert result.util_map.shape == (2, 2)


def test_price_increases_with_willingness_to_pay(config):
    """WTP cao hơn ⇒ Provider đặt giá cao hơn (cột λ giữ nguyên)."""
    result = sensitivity_analysis(
        config,
        wi_values=np.array([6.0, 16.0]),
        lambda_values=np.array([0.05]),
        algo=AlgorithmConfig(max_iter=150),
    )
    assert result.price_map[1, 0] > result.price_map[0, 0]


def test_utilization_map_within_percentage_range(config):
    result = sensitivity_analysis(
        config,
        wi_values=np.array([6.0, 12.0]),
        lambda_values=np.array([0.05, 0.20]),
        algo=AlgorithmConfig(max_iter=100),
    )
    assert result.util_map.min() >= 0.0
    assert result.util_map.max() <= 100.0 + 1e-9


def test_headline_welfare_gain_on_base_config(config):
    """Kết quả chủ đạo của nghiên cứu: SW cải thiện đáng kể so với định giá tĩnh."""
    from stackelberg import compare_with_static, stackelberg_equilibrium

    dynamic = stackelberg_equilibrium(config)
    gain = compare_with_static(dynamic.social_welfare, static_pricing(config).social_welfare)
    assert gain > 30.0
