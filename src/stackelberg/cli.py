"""CLI chạy lại toàn bộ pipeline mô phỏng của nghiên cứu.

    python -m stackelberg --all                 # chạy mọi thí nghiệm
    python -m stackelberg --equilibrium --spike # chỉ chạy một phần
    python -m stackelberg --all --no-figures    # chỉ xuất CSV, không vẽ hình

Kết quả số ghi vào `results/*.csv`, hình vẽ ghi vào `figures/*.png`.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # phải đặt trước khi import pyplot: pipeline chạy không cần GUI

import pandas as pd
from matplotlib.figure import Figure

from .baselines import compare_with_static, static_pricing
from .config import AlgorithmConfig, default_config
from .equilibrium import stackelberg_equilibrium
from .experiments import (
    demand_spike_analysis,
    scalability_analysis,
    sensitivity_analysis,
    uniqueness_analysis,
)
from .gas import gas_cost_table
from .plotting import (
    apply_style,
    plot_demand_spike,
    plot_equilibrium,
    plot_gas_cost,
    plot_scalability,
    plot_sensitivity,
    plot_uniqueness,
    save_figure,
)

EXPERIMENTS = ("equilibrium", "spike", "uniqueness", "scalability", "gas", "sensitivity")


def _banner(title: str) -> None:
    print()
    print("=" * 72)
    print(f"  {title}")
    print("=" * 72)


def _emit(fig: Figure, path: Path) -> None:
    """Lưu hình rồi in đường dẫn đã ghi."""
    print(f"  → {save_figure(fig, path)}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m stackelberg",
        description=(
            "Mô phỏng trò chơi Stackelberg cho định giá động "
            "trên nền tảng điện toán đám mây phi tập trung."
        ),
    )
    parser.add_argument("--all", action="store_true", help="chạy toàn bộ thí nghiệm")
    for name in EXPERIMENTS:
        parser.add_argument(f"--{name}", action="store_true", help=f"chạy thí nghiệm '{name}'")
    parser.add_argument("--seed", type=int, default=42, help="seed tái lập (mặc định 42)")
    parser.add_argument(
        "--figures-dir", type=Path, default=Path("figures"), help="thư mục lưu hình"
    )
    parser.add_argument("--results-dir", type=Path, default=Path("results"), help="thư mục lưu CSV")
    parser.add_argument("--no-figures", action="store_true", help="bỏ qua việc vẽ hình")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    selected = {name for name in EXPERIMENTS if getattr(args, name)}
    if args.all or not selected:
        selected = set(EXPERIMENTS)

    apply_style()
    args.results_dir.mkdir(parents=True, exist_ok=True)
    config = default_config(seed=args.seed)
    draw = not args.no_figures

    # Điểm cân bằng cơ sở: các thí nghiệm khác cũng cần baseline tĩnh của nó.
    _banner("ĐIỂM CÂN BẰNG STACKELBERG (cấu hình cơ sở)")
    result = stackelberg_equilibrium(config, verbose=True)
    baseline = static_pricing(config)
    sw_gain = compare_with_static(result.social_welfare, baseline.social_welfare)

    print()
    print(f"  p* = {result.prices.round(4)}")
    print(f"  Hội tụ: {result.converged} sau {result.iterations} vòng lặp")
    print(
        f"  SW: tĩnh {baseline.social_welfare:.4f} → động {result.social_welfare:.4f}"
        f" ({sw_gain:+.1f}%)"
    )
    print(
        f"  Hiệu suất tài nguyên: {result.resource_util * 100:.1f}%"
        f" (tĩnh {baseline.resource_util * 100:.1f}%)"
    )

    summary: dict[str, object] = {
        "sw_static": baseline.social_welfare,
        "sw_dynamic": result.social_welfare,
        "sw_gain_pct": sw_gain,
        "util_dynamic_pct": result.resource_util * 100,
        "util_static_pct": baseline.resource_util * 100,
        "iterations": result.iterations,
        "converged": result.converged,
    }

    if "equilibrium" in selected:
        pd.DataFrame(
            {
                "provider": [f"P{j + 1}" for j in range(config.n_providers)],
                "cv": config.cv,
                "price_star": result.prices,
                "markup": result.prices - config.cv,
                "demand": result.demand_per_provider,
                "r_max": config.r_max,
                "util_pct": result.demand_per_provider / config.r_max * 100,
            }
        ).to_csv(args.results_dir / "equilibrium.csv", index=False)
        if draw:
            _emit(
                plot_equilibrium(result, baseline, config),
                args.figures_dir / "fig1_stackelberg_equilibrium.png",
            )

    if "spike" in selected:
        _banner("BIẾN ĐỘNG CẦU ĐỘT BIẾN")
        df_spike = demand_spike_analysis(config)
        print(df_spike.to_string(index=False, float_format="{:.3f}".format))
        df_spike.to_csv(args.results_dir / "demand_spike.csv", index=False)
        summary["spike_mean_sw_gain_pct"] = float(df_spike["sw_gain_pct"].mean())
        if draw:
            _emit(plot_demand_spike(df_spike), args.figures_dir / "fig2_demand_spike.png")

    if "uniqueness" in selected:
        _banner("TÍNH DUY NHẤT CỦA ĐIỂM CÂN BẰNG")
        uniq = uniqueness_analysis(config)
        print(f"  p* trung bình: {uniq.mean_prices.round(5)}")
        print(f"  Độ lệch chuẩn: {uniq.std_prices.round(6)}")
        print(f"  CV lớn nhất:   {uniq.max_cv_percent:.4f}%  → duy nhất: {uniq.is_unique()}")
        print(f"  SW: {uniq.social_welfares.mean():.4f} ± {uniq.social_welfares.std():.2e}")
        pd.DataFrame(
            uniq.equilibria,
            columns=[f"p_star_P{j + 1}" for j in range(config.n_providers)],
        ).assign(social_welfare=uniq.social_welfares).to_csv(
            args.results_dir / "uniqueness.csv", index=False
        )
        summary["uniqueness_max_cv_pct"] = uniq.max_cv_percent
        if draw:
            _emit(
                plot_uniqueness(uniq, baseline.social_welfare),
                args.figures_dir / "fig3_uniqueness.png",
            )

    if "scalability" in selected:
        _banner("KHẢ NĂNG MỞ RỘNG (SCALABILITY)")
        df_scale = scalability_analysis()
        print(df_scale.to_string(index=False, float_format="{:.3f}".format))
        df_scale.to_csv(args.results_dir / "scalability.csv", index=False)
        if draw:
            _emit(plot_scalability(df_scale), args.figures_dir / "fig4_scalability.png")

    if "gas" in selected:
        _banner("CHI PHÍ GAS: HYBRID vs FULL ON-CHAIN")
        df_gas = gas_cost_table()
        print(df_gas.to_string(index=False, float_format="{:.2f}".format))
        df_gas.to_csv(args.results_dir / "gas_cost.csv", index=False)
        summary["gas_mean_saving_pct"] = float(df_gas["saving_pct"].mean())
        print(f"\n  Tiết kiệm Gas trung bình: {df_gas['saving_pct'].mean():.1f}%")
        if draw:
            _emit(plot_gas_cost(df_gas), args.figures_dir / "fig5_gas_cost.png")

    if "sensitivity" in selected:
        _banner("ĐỘ NHẠY THEO WTP VÀ ĐỘ TRỄ")
        sens = sensitivity_analysis(config, algo=AlgorithmConfig(max_iter=200))
        print(f"  Lưới {sens.price_map.shape[0]}×{sens.price_map.shape[1]} kịch bản đã chạy.")
        print(f"  p* trong khoảng [{sens.price_map.min():.3f}, {sens.price_map.max():.3f}]")
        pd.DataFrame(
            sens.price_map,
            index=[f"wi={v:.2f}" for v in sens.wi_values],
            columns=[f"lam={v:.3f}" for v in sens.lambda_values],
        ).to_csv(args.results_dir / "sensitivity_price.csv")
        if draw:
            _emit(plot_sensitivity(sens), args.figures_dir / "fig6_sensitivity_heatmap.png")

    pd.DataFrame([summary]).to_csv(args.results_dir / "summary.csv", index=False)
    _banner("HOÀN TẤT")
    print(f"  CSV:   {args.results_dir.resolve()}")
    if draw:
        print(f"  Hình:  {args.figures_dir.resolve()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
