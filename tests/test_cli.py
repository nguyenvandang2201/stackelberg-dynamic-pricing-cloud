"""Kiểm thử pipeline CLI.

Chạy CLI với thư mục xuất tạm để không đụng vào `figures/` và `results/` của repo.
Các thí nghiệm nặng (scalability, sensitivity) chỉ chạy trong một test riêng.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from stackelberg import scalability_analysis, sensitivity_analysis
from stackelberg.cli import EXPERIMENTS, build_parser, main


def run_cli(tmp_path, *args: str) -> int:
    return main(
        [
            *args,
            "--figures-dir",
            str(tmp_path / "figures"),
            "--results-dir",
            str(tmp_path / "results"),
        ]
    )


def test_parser_exposes_flag_per_experiment():
    parser = build_parser()
    flags = {action.dest for action in parser._actions}
    assert set(EXPERIMENTS) <= flags


def test_equilibrium_run_writes_csv_and_figure(tmp_path):
    assert run_cli(tmp_path, "--equilibrium") == 0
    assert (tmp_path / "results" / "equilibrium.csv").exists()
    assert (tmp_path / "figures" / "fig1_stackelberg_equilibrium.png").exists()


def test_equilibrium_csv_has_one_row_per_provider(tmp_path):
    run_cli(tmp_path, "--equilibrium")
    df = pd.read_csv(tmp_path / "results" / "equilibrium.csv")
    assert len(df) == 5
    assert (df["price_star"] > df["cv"]).all()


def test_no_figures_flag_skips_drawing(tmp_path):
    assert run_cli(tmp_path, "--equilibrium", "--no-figures") == 0
    assert (tmp_path / "results" / "equilibrium.csv").exists()
    assert not (tmp_path / "figures").exists()


def test_summary_matches_published_results(tmp_path):
    """summary.csv phải khớp các con số trong docs/RESULTS.md."""
    run_cli(tmp_path, "--equilibrium", "--no-figures")
    s = pd.read_csv(tmp_path / "results" / "summary.csv").iloc[0]
    assert s["sw_dynamic"] == pytest.approx(52.6672, abs=1e-3)
    assert s["sw_static"] == pytest.approx(26.4488, abs=1e-3)
    assert s["sw_gain_pct"] == pytest.approx(99.129, abs=1e-2)
    assert s["util_dynamic_pct"] == pytest.approx(43.281, abs=1e-2)
    assert s["iterations"] == 38
    assert bool(s["converged"])


def test_gas_and_spike_runs(tmp_path):
    assert run_cli(tmp_path, "--gas", "--spike", "--no-figures") == 0
    assert (tmp_path / "results" / "gas_cost.csv").exists()
    assert (tmp_path / "results" / "demand_spike.csv").exists()
    s = pd.read_csv(tmp_path / "results" / "summary.csv").iloc[0]
    assert s["gas_mean_saving_pct"] == pytest.approx(95.133, abs=1e-2)


def test_uniqueness_run(tmp_path):
    assert run_cli(tmp_path, "--uniqueness", "--no-figures") == 0
    df = pd.read_csv(tmp_path / "results" / "uniqueness.csv")
    assert len(df) == 20
    assert pd.read_csv(tmp_path / "results" / "summary.csv").iloc[0]["uniqueness_max_cv_pct"] < 1.0


def test_seed_is_configurable(tmp_path):
    """Seed khác cho điểm cân bằng khác — xác nhận cờ --seed có tác dụng thật."""
    run_cli(tmp_path / "a", "--equilibrium", "--no-figures")
    run_cli(tmp_path / "b", "--equilibrium", "--no-figures", "--seed", "7")
    sw_default = pd.read_csv(tmp_path / "a" / "results" / "summary.csv").iloc[0]["sw_dynamic"]
    sw_seed7 = pd.read_csv(tmp_path / "b" / "results" / "summary.csv").iloc[0]["sw_dynamic"]
    assert sw_default != pytest.approx(sw_seed7)


@pytest.mark.slow
def test_full_pipeline_writes_all_outputs(tmp_path):
    assert run_cli(tmp_path, "--all") == 0
    for name in (
        "fig1_stackelberg_equilibrium.png",
        "fig2_demand_spike.png",
        "fig3_uniqueness.png",
        "fig4_scalability.png",
        "fig5_gas_cost.png",
        "fig6_sensitivity_heatmap.png",
    ):
        assert (tmp_path / "figures" / name).exists(), name
    for name in (
        "equilibrium.csv",
        "demand_spike.csv",
        "uniqueness.csv",
        "scalability.csv",
        "gas_cost.csv",
        "sensitivity_price.csv",
        "summary.csv",
    ):
        assert (tmp_path / "results" / name).exists(), name


def test_no_flags_runs_everything(tmp_path, monkeypatch):
    """Không truyền cờ nào thì mặc định chạy toàn bộ, giống --all.

    Thay hai thí nghiệm nặng nhất bằng bản thu nhỏ để test chạy nhanh, nhưng vẫn
    đi qua đúng nhánh điều phối của CLI.
    """
    called = set()

    def small_sensitivity(config, **kwargs):
        called.add("sensitivity")
        return sensitivity_analysis(
            config, wi_values=np.array([8.0]), lambda_values=np.array([0.1]), **kwargs
        )

    def small_scalability(**kwargs):
        called.add("scalability")
        return scalability_analysis(provider_counts=(2,), n_consumers=6)

    monkeypatch.setattr("stackelberg.cli.sensitivity_analysis", small_sensitivity)
    monkeypatch.setattr("stackelberg.cli.scalability_analysis", small_scalability)

    assert run_cli(tmp_path, "--no-figures") == 0
    assert called == {"sensitivity", "scalability"}
    # Mọi thí nghiệm đều đã ghi CSV của mình
    assert len(list((tmp_path / "results").glob("*.csv"))) == 7
