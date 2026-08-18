"""Kiểm thử module vẽ hình.

Không so sánh pixel — chỉ kiểm mỗi hàm dựng được Figure đúng số panel, các trục
có nhãn/tiêu đề, và `save_figure` ghi ra file thật. Đủ để bắt lỗi cấu trúc (sai
tên cột DataFrame, sai shape) mà không giòn theo phiên bản matplotlib.
"""

from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pytest

from stackelberg import (
    AlgorithmConfig,
    default_config,
    demand_spike_analysis,
    gas_cost_table,
    scalability_analysis,
    sensitivity_analysis,
    stackelberg_equilibrium,
    static_pricing,
    uniqueness_analysis,
)
from stackelberg.plotting import (
    apply_style,
    plot_demand_spike,
    plot_equilibrium,
    plot_gas_cost,
    plot_scalability,
    plot_sensitivity,
    plot_uniqueness,
    save_figure,
)


@pytest.fixture(scope="module")
def config():
    return default_config()


@pytest.fixture(scope="module")
def result(config):
    return stackelberg_equilibrium(config)


@pytest.fixture(scope="module")
def baseline(config):
    return static_pricing(config)


@pytest.fixture(autouse=True)
def close_figures():
    yield
    plt.close("all")


def test_apply_style_sets_dpi():
    apply_style()
    assert plt.rcParams["figure.dpi"] == 120


def test_plot_equilibrium_has_six_panels(result, baseline, config):
    fig = plot_equilibrium(result, baseline, config)
    assert len(fig.axes) >= 6
    assert all(ax.get_title() for ax in fig.axes[:6])


def test_plot_equilibrium_draws_every_provider(result, baseline, config):
    """Panel hội tụ giá phải có một đường cho mỗi Provider (cộng đường p* trung bình)."""
    fig = plot_equilibrium(result, baseline, config)
    assert len(fig.axes[0].get_lines()) == config.n_providers + 1


def test_plot_demand_spike_panels(config):
    df = demand_spike_analysis(config, spike_factors=(1.0, 2.0))
    fig = plot_demand_spike(df)
    assert len(fig.axes) == 3
    assert fig.axes[0].get_xlabel() == "Hệ số cầu đột biến"


def test_plot_uniqueness_panels(config, baseline):
    fig = plot_uniqueness(uniqueness_analysis(config, n_trials=4), baseline.social_welfare)
    assert len(fig.axes) == 2


def test_plot_scalability_panels():
    fig = plot_scalability(scalability_analysis(provider_counts=(2, 4), n_consumers=8))
    assert len(fig.axes) == 3


def test_plot_gas_cost_panels():
    fig = plot_gas_cost(gas_cost_table())
    assert len(fig.axes) == 2


def test_plot_sensitivity_panels(config):
    sens = sensitivity_analysis(
        config,
        wi_values=np.array([6.0, 12.0]),
        lambda_values=np.array([0.05, 0.20]),
        algo=AlgorithmConfig(max_iter=100),
    )
    fig = plot_sensitivity(sens)
    # 3 heatmap + 3 colorbar
    assert len(fig.axes) == 6


def test_save_figure_writes_file(tmp_path):
    fig = plt.figure()
    path = save_figure(fig, tmp_path / "sub" / "hinh.png")
    assert path.exists()
    assert path.stat().st_size > 0


def test_save_figure_creates_parent_directory(tmp_path):
    target = tmp_path / "a" / "b" / "c.png"
    save_figure(plt.figure(), target)
    assert target.parent.is_dir()
