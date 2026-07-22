"""Vẽ 6 hình kết quả của nghiên cứu.

Mỗi hàm nhận kết quả thí nghiệm, trả về `matplotlib.figure.Figure` và không tự
gọi `plt.show()` — nhờ vậy dùng được cả trong notebook và trong pipeline CLI
(backend `Agg`, chỉ lưu file).
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.figure import Figure

from .baselines import StaticPricingResult
from .config import COLORS, SystemConfig
from .equilibrium import EquilibriumResult
from .experiments import SensitivityResult, UniquenessResult

__all__ = [
    "apply_style",
    "plot_equilibrium",
    "plot_demand_spike",
    "plot_uniqueness",
    "plot_scalability",
    "plot_gas_cost",
    "plot_sensitivity",
    "save_figure",
]


def apply_style() -> None:
    """Áp style đồ thị dùng chung cho mọi hình trong nghiên cứu."""
    plt.rcParams.update(
        {
            "figure.dpi": 120,
            "font.family": "DejaVu Sans",
            "axes.titlesize": 13,
            "axes.labelsize": 11,
            "legend.fontsize": 10,
            "xtick.labelsize": 9,
            "ytick.labelsize": 9,
        }
    )


def save_figure(fig: Figure, path: str | Path, dpi: int = 150) -> Path:
    """Lưu hình ra file, tự tạo thư mục cha nếu chưa có."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=dpi, bbox_inches="tight")
    return path


def plot_equilibrium(
    result: EquilibriumResult,
    static: StaticPricingResult,
    config: SystemConfig,
) -> Figure:
    """Hình 1 — Hội tụ của thuật toán và so sánh chỉ số với định giá tĩnh."""
    fig, axes = plt.subplots(2, 3, figsize=(16, 9))
    fig.suptitle(
        "Phân tích Điểm Cân bằng Stackelberg\nMô hình Định giá Động Web3 Cloud",
        fontsize=14,
        fontweight="bold",
        y=1.01,
    )
    history = result.history
    iters = np.arange(len(history))
    m = config.n_providers
    sw_gain = (result.social_welfare - static.social_welfare) / abs(static.social_welfare) * 100

    # ① Hội tụ giá
    ax = axes[0, 0]
    price_hist = history.price_matrix
    for j in range(m):
        ax.plot(
            iters, price_hist[:, j], label=f"Provider {j + 1}", color=COLORS[j % len(COLORS)], lw=2
        )
    ax.axhline(result.prices.mean(), color="k", ls="--", lw=1, alpha=0.5, label="p* (mean)")
    ax.set(title="① Hội tụ Giá của Providers", xlabel="Vòng lặp", ylabel="Giá ($/đơn vị)")
    ax.legend(loc="upper right", fontsize=8)
    ax.grid(alpha=0.3)

    # ② Lợi ích xã hội
    ax = axes[0, 1]
    ax.plot(iters, history.social_welfare, color="#2196F3", lw=2.5, label="Stackelberg (Động)")
    ax.axhline(
        static.social_welfare,
        color="#F44336",
        ls="--",
        lw=2,
        label=f"Định giá Tĩnh ({static.social_welfare:.2f})",
    )
    ax.fill_between(
        iters,
        history.social_welfare,
        static.social_welfare,
        where=[v > static.social_welfare for v in history.social_welfare],
        alpha=0.15,
        color="#4CAF50",
        label=f"+{sw_gain:.1f}% SW",
    )
    ax.set(title="② Lợi ích Xã hội (Social Welfare)", xlabel="Vòng lặp", ylabel="SW")
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3)

    # ③ Hiệu suất tài nguyên
    ax = axes[0, 2]
    ax.plot(
        iters,
        [u * 100 for u in history.resource_util],
        color="#4CAF50",
        lw=2.5,
        label="Stackelberg",
    )
    ax.axhline(
        static.resource_util * 100,
        color="#F44336",
        ls="--",
        lw=2,
        label=f"Tĩnh ({static.resource_util * 100:.1f}%)",
    )
    ax.axhspan(85, 92, alpha=0.12, color="#FF9800", label="Zone mục tiêu [85%-92%]")
    ax.set(
        title="③ Hiệu suất Sử dụng Tài nguyên",
        xlabel="Vòng lặp",
        ylabel="Utilization (%)",
        ylim=(0, 105),
    )
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3)

    # ④ Tốc độ hội tụ
    ax = axes[1, 0]
    gaps = history.convergence_gap
    ax.semilogy(iters, gaps, color="#9C27B0", lw=2)
    ax.axvline(
        result.iterations - 1,
        color="g",
        ls=":",
        lw=2,
        label=f"Hội tụ tại iter={result.iterations - 1}",
    )
    ax.set(title="④ Tốc độ Hội tụ (log scale)", xlabel="Vòng lặp", ylabel="||Δp|| (log)")
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3, which="both")

    # ⑤ So sánh chỉ số kinh tế
    ax = axes[1, 1]
    metrics = ["Lợi ích XH\n(Social Welfare)", "Lợi nhuận\nProvider", "Thặng dư\nConsumer"]
    vals_static = [static.social_welfare, static.provider_profit, static.consumer_surplus]
    vals_dynamic = [result.social_welfare, result.provider_profit, result.consumer_surplus]
    x = np.arange(len(metrics))
    ax.bar(x - 0.175, vals_static, 0.35, label="Định giá Tĩnh", color="#F44336", alpha=0.85)
    bars = ax.bar(x + 0.175, vals_dynamic, 0.35, label="Stackelberg", color="#2196F3", alpha=0.85)
    for bar in bars:
        height = bar.get_height()
        if height > 0:
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                height + 0.1,
                f"{height:.1f}",
                ha="center",
                va="bottom",
                fontsize=7.5,
                fontweight="bold",
            )
    ax.set(title=f"⑤ So sánh Chỉ số Kinh tế\n(SW tăng {sw_gain:.1f}%)", xticks=x)
    ax.set_xticklabels(metrics, fontsize=9)
    ax.legend(fontsize=9)
    ax.grid(alpha=0.3, axis="y")

    # ⑥ Phân bổ tài nguyên
    ax = axes[1, 2]
    x = np.arange(m)
    ax.bar(x - 0.2, static.demand_per_provider, 0.4, label="Tĩnh", color="#F44336", alpha=0.8)
    ax.bar(
        x + 0.2, result.demand_per_provider, 0.4, label="Stackelberg", color="#2196F3", alpha=0.8
    )
    ax.plot(x, config.r_max, "k--s", lw=2, ms=6, label="Rmax")
    ax.set(
        title="⑥ Phân bổ Tài nguyên mỗi Provider",
        xlabel="Provider",
        ylabel="Lượng tài nguyên",
        xticks=x,
    )
    ax.set_xticklabels([f"P{j + 1}" for j in range(m)])
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3, axis="y")

    fig.tight_layout()
    return fig


def plot_demand_spike(df: pd.DataFrame) -> Figure:
    """Hình 2 — Ổn định của hệ thống dưới cầu đột biến."""
    fig, axes = plt.subplots(1, 3, figsize=(16, 5))
    fig.suptitle(
        "Hiệu năng Hệ thống Dưới Biến động Cầu Đột biến\n"
        "(Chứng minh tính Ổn định của Thuật toán Stackelberg)",
        fontsize=13,
        fontweight="bold",
    )
    labels = [f"{sf}×" for sf in df["spike"]]
    static_price = float(df["price_static"].iloc[0])

    ax = axes[0]
    ax.plot(df["spike"], df["price_dynamic"], "b-o", lw=2.5, ms=8, label="Stackelberg (Động)")
    ax.axhline(static_price, color="r", ls="--", lw=2, label=f"Tĩnh ({static_price:.2f})")
    ax.fill_between(df["spike"], df["price_dynamic"], static_price, alpha=0.12, color="blue")
    ax.set(
        title="① Phản ứng Giá Động",
        xlabel="Hệ số cầu đột biến",
        ylabel="Giá trung bình ($/đơn vị)",
        xticks=df["spike"],
    )
    ax.set_xticklabels(labels)
    ax.legend()
    ax.grid(alpha=0.3)

    ax = axes[1]
    ax.plot(df["spike"], df["sw_dynamic"], "b-o", lw=2.5, ms=8, label="Stackelberg")
    ax.plot(df["spike"], df["sw_static"], "r--s", lw=2, ms=7, label="Định giá Tĩnh")
    for _, row in df.iterrows():
        ax.annotate(
            f"+{row['sw_gain_pct']:.0f}%",
            xy=(row["spike"], (row["sw_dynamic"] + row["sw_static"]) / 2),
            ha="center",
            fontsize=7.5,
            color="green",
            fontweight="bold",
        )
    ax.set(
        title="② Lợi ích Xã hội",
        xlabel="Hệ số cầu đột biến",
        ylabel="Social Welfare",
        xticks=df["spike"],
    )
    ax.set_xticklabels(labels)
    ax.legend()
    ax.grid(alpha=0.3)

    ax = axes[2]
    ax.plot(df["spike"], df["util_dynamic"], "b-o", lw=2.5, ms=8, label="Stackelberg")
    ax.plot(df["spike"], df["util_static"], "r--s", lw=2, ms=7, label="Định giá Tĩnh")
    ax.axhspan(83, 94, alpha=0.15, color="#FF9800", label="Target Zone [83%-94%]")
    ax.axhline(85, color="#FF9800", ls=":", lw=1)
    ax.axhline(92, color="#FF9800", ls=":", lw=1)
    ax.set(
        title="③ Hiệu suất Tài nguyên\n(mục tiêu 85-92%)",
        xlabel="Hệ số cầu đột biến",
        ylabel="Utilization (%)",
        ylim=(0, 110),
        xticks=df["spike"],
    )
    ax.set_xticklabels(labels)
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3)

    fig.tight_layout()
    return fig


def plot_uniqueness(result: UniquenessResult, static_welfare: float) -> Figure:
    """Hình 3 — Phân tán p* và SW qua nhiều điểm khởi tạo ngẫu nhiên."""
    n_trials, m = result.equilibria.shape
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    fig.suptitle(
        f"Kiểm chứng Tính Duy nhất của Điểm Cân bằng Stackelberg\n"
        f"({n_trials} điểm khởi tạo ngẫu nhiên)",
        fontsize=13,
        fontweight="bold",
    )
    mean_p, std_p = result.mean_prices, result.std_prices

    ax = axes[0]
    for j in range(m):
        ax.scatter(
            [j + 1] * n_trials,
            result.equilibria[:, j],
            alpha=0.6,
            s=50,
            color=COLORS[j % len(COLORS)],
        )
        ax.errorbar(
            j + 1, mean_p[j], yerr=std_p[j] * 2, fmt="D", color="black", ms=8, capsize=8, zorder=5
        )
    ax.set(
        title="Phân tán p* qua các lần chạy\n(errorbar = ±2σ)",
        xlabel="Provider",
        ylabel="Giá cân bằng p*",
        xticks=range(1, m + 1),
    )
    ax.set_xticklabels([f"P{j + 1}\nμ={mean_p[j]:.3f}\nσ={std_p[j]:.1e}" for j in range(m)])
    ax.grid(alpha=0.3)

    ax = axes[1]
    ax.hist(result.social_welfares, bins=15, color="#2196F3", alpha=0.8, edgecolor="white")
    ax.axvline(
        result.social_welfares.mean(),
        color="r",
        lw=2,
        label=f"Mean = {result.social_welfares.mean():.4f}",
    )
    ax.axvline(
        static_welfare, color="orange", lw=2, ls="--", label=f"Static SW = {static_welfare:.4f}"
    )
    ax.set(
        title=f"Phân phối SW qua {n_trials} lần chạy\n"
        f"σ = {result.social_welfares.std():.2e} (rất nhỏ → duy nhất)",
        xlabel="Social Welfare",
        ylabel="Tần số",
    )
    ax.legend()
    ax.grid(alpha=0.3)

    fig.tight_layout()
    return fig


def plot_scalability(df: pd.DataFrame) -> Figure:
    """Hình 4 — Thời gian chạy và chất lượng nghiệm theo số Provider M."""
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))
    fig.suptitle(
        "Phân tích Khả năng Mở rộng (Scalability) của Thuật toán Stackelberg",
        fontsize=13,
        fontweight="bold",
    )

    ax = axes[0]
    ax.plot(df["M"], df["runtime_s"], "b-o", lw=2.5, ms=8)
    for _, row in df.iterrows():
        ax.annotate(
            f"{row['runtime_s']:.2f}s",
            xy=(row["M"], row["runtime_s"]),
            xytext=(5, 5),
            textcoords="offset points",
            fontsize=8,
        )
    ax.set(title="① Thời gian Thực thi vs M", xlabel="Số Providers (M)", ylabel="Thời gian (giây)")
    ax.grid(alpha=0.3)

    ax = axes[1]
    ax.plot(df["M"], df["sw_gain_pct"], "g-o", lw=2.5, ms=8)
    ax.axhline(38, color="r", ls="--", lw=2, label="Mục tiêu 38%")
    ax.fill_between(
        df["M"],
        df["sw_gain_pct"],
        38,
        where=[v >= 38 for v in df["sw_gain_pct"]],
        alpha=0.15,
        color="green",
    )
    ax.set(
        title="② Cải thiện Lợi ích Xã hội vs M",
        xlabel="Số Providers (M)",
        ylabel="Cải thiện SW (%)",
    )
    ax.legend()
    ax.grid(alpha=0.3)

    ax = axes[2]
    ax.plot(df["M"], df["util_dynamic"], "m-o", lw=2.5, ms=8)
    ax.axhspan(83, 94, alpha=0.15, color="orange", label="Target [83-94%]")
    ax.set(
        title="③ Hiệu suất Tài nguyên vs M",
        xlabel="Số Providers (M)",
        ylabel="Resource Utilization (%)",
        ylim=(0, 110),
    )
    ax.legend()
    ax.grid(alpha=0.3)

    fig.tight_layout()
    return fig


def plot_gas_cost(df: pd.DataFrame) -> Figure:
    """Hình 5 — Chi phí Gas: Hybrid Off-chain/On-chain vs Full On-chain."""
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.5))
    fig.suptitle(
        "Kiến trúc Lai Hybrid Off-chain/On-chain\nLợi thế Chi phí Gas so với Full On-chain",
        fontsize=13,
        fontweight="bold",
    )
    labels = [f"M={row['M']}\nN={row['N']}" for _, row in df.iterrows()]
    x = range(len(labels))

    ax = axes[0]
    ax.semilogy(x, df["cost_full_usd"], "r-o", lw=2.5, ms=8, label="Full On-chain")
    ax.semilogy(x, df["cost_hybrid_usd"], "b-s", lw=2.5, ms=8, label="Hybrid (Off/On)")
    ax.set(
        title="① So sánh Chi phí Gas (USD)", ylabel="Chi phí Gas (USD, log scale)", xticks=list(x)
    )
    ax.set_xticklabels(labels, fontsize=8)
    ax.legend()
    ax.grid(alpha=0.3, which="both")

    ax = axes[1]
    bars = ax.bar(
        x,
        df["saving_pct"],
        color=[plt.cm.RdYlGn(v / 100) for v in df["saving_pct"]],
        alpha=0.9,
        edgecolor="white",
        lw=1.5,
    )
    for bar, pct in zip(bars, df["saving_pct"], strict=True):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.3,
            f"{pct:.1f}%",
            ha="center",
            va="bottom",
            fontweight="bold",
            fontsize=9,
        )
    ax.axhline(90, color="r", ls="--", lw=1.5, alpha=0.7, label="Ngưỡng 90%")
    ax.set(
        title="② Tỉ lệ Tiết kiệm Chi phí Gas",
        ylabel="Tỉ lệ tiết kiệm Gas (%)",
        ylim=(0, 105),
        xticks=list(x),
    )
    ax.set_xticklabels(labels, fontsize=8)
    ax.legend()
    ax.grid(alpha=0.3, axis="y")

    fig.tight_layout()
    return fig


def plot_sensitivity(result: SensitivityResult) -> Figure:
    """Hình 6 — Heatmap độ nhạy của điểm cân bằng theo w_i và λ_i."""
    import seaborn as sns

    fig, axes = plt.subplots(1, 3, figsize=(17, 5))
    fig.suptitle(
        "Phân tích Độ nhạy: Ảnh hưởng của WTP (wi) và Độ trễ (λi) đến Điểm Cân bằng",
        fontsize=13,
        fontweight="bold",
    )
    y_ticks = [f"{v:.1f}" for v in result.wi_values]
    x_ticks = [f"{v:.2f}" for v in result.lambda_values]

    panels = [
        (result.price_map, "YlOrRd", ".2f", "Giá cân bằng p* ($/đơn vị)", "① Giá cân bằng p*", {}),
        (result.welfare_map, "Blues", ".1f", "Social Welfare", "② Social Welfare", {}),
        (
            result.util_map,
            "RdYlGn",
            ".1f",
            "Utilization (%)",
            "③ Hiệu suất Tài nguyên (%)",
            {"vmin": 0, "vmax": 100},
        ),
    ]
    for ax, (data, cmap, fmt, cbar_label, title, extra) in zip(axes, panels, strict=True):
        sns.heatmap(
            data,
            ax=ax,
            cmap=cmap,
            xticklabels=x_ticks,
            yticklabels=y_ticks,
            annot=True,
            fmt=fmt,
            annot_kws={"size": 7},
            cbar_kws={"label": cbar_label},
            **extra,
        )
        ax.set(title=title, xlabel="Hệ số độ trễ λ", ylabel="WTP (wi)")
        ax.tick_params(axis="x", rotation=45)

    fig.tight_layout()
    return fig
