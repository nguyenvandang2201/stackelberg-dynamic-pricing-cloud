"""Mô hình chi phí Gas: kiến trúc Hybrid Off-chain/On-chain vs Full On-chain.

Kiểm chứng Chương 3.2 của nghiên cứu. Điểm cốt lõi:

- **Full on-chain**: mọi bước lặp của thuật toán chạy trong smart contract, nên
  chi phí tỉ lệ với *số vòng lặp hội tụ* — đại lượng tăng theo quy mô (M, N).
- **Hybrid**: thuật toán chạy off-chain, on-chain chỉ verify một zk-SNARK proof
  (chi phí *cố định*, không phụ thuộc số vòng lặp) rồi khoá/giải ngân escrow
  theo từng Consumer.

Số liệu gas là ước lượng theo benchmark Ethereum, dùng để so sánh bậc độ lớn.
"""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

__all__ = ["GasModel", "GasScenario", "gas_cost_table", "DEFAULT_SCENARIOS"]

GWEI_TO_ETH = 1e-9


@dataclass(frozen=True)
class GasModel:
    """Đơn giá gas và các hằng số chi phí (đơn vị gas)."""

    gas_price_gwei: float = 30.0
    eth_usd: float = 3000.0

    # Full on-chain: tính toán lặp ngay trên chuỗi
    onchain_gradient_step: int = 800_000
    onchain_per_provider: int = 200_000
    onchain_per_consumer: int = 150_000

    # Hybrid: chỉ settlement trên chuỗi
    hybrid_zksnark_verify: int = 50_000  # cố định, không phụ thuộc M, N hay số vòng lặp
    hybrid_escrow_lock: int = 40_000
    hybrid_settlement: int = 35_000

    def to_usd(self, gas_units: float) -> float:
        """Quy đổi lượng gas sang USD."""
        return gas_units * self.gas_price_gwei * GWEI_TO_ETH * self.eth_usd

    def full_onchain_gas(self, n_providers: int, n_consumers: int, iterations: int) -> int:
        """Tổng gas của kiến trúc Full On-chain."""
        return (
            self.onchain_gradient_step * iterations
            + self.onchain_per_provider * n_providers
            + self.onchain_per_consumer * n_consumers
        )

    def hybrid_gas(self, n_providers: int, n_consumers: int, iterations: int) -> int:
        """Tổng gas của kiến trúc Hybrid.

        `n_providers` và `iterations` không xuất hiện trong công thức — đó chính
        là kết luận của nghiên cứu: chi phí on-chain độc lập với độ phức tạp của
        thuật toán, chỉ tỉ lệ với số Consumer cần khoá/giải ngân escrow.
        """
        return (
            self.hybrid_zksnark_verify
            + (self.hybrid_escrow_lock + self.hybrid_settlement) * n_consumers
        )


@dataclass(frozen=True)
class GasScenario:
    """Một kịch bản quy mô kèm số vòng lặp hội tụ ước lượng."""

    n_providers: int
    n_consumers: int
    iterations: int


# Ước lượng số vòng lặp hội tụ lấy từ phân tích scalability (mục 9 của notebook).
DEFAULT_SCENARIOS: tuple[GasScenario, ...] = (
    GasScenario(3, 10, 45),
    GasScenario(5, 20, 60),
    GasScenario(8, 30, 80),
    GasScenario(10, 50, 95),
    GasScenario(15, 100, 120),
    GasScenario(20, 200, 150),
)


def gas_cost_table(
    scenarios: tuple[GasScenario, ...] = DEFAULT_SCENARIOS,
    model: GasModel | None = None,
) -> pd.DataFrame:
    """Bảng so sánh chi phí Gas giữa hai kiến trúc trên các kịch bản quy mô.

    Returns:
        DataFrame với các cột M, N, iterations, gas/chi phí USD của hai kiến
        trúc, và tỉ lệ tiết kiệm (%).
    """
    model = model or GasModel()
    rows = []
    for sc in scenarios:
        gas_full = model.full_onchain_gas(sc.n_providers, sc.n_consumers, sc.iterations)
        gas_hybrid = model.hybrid_gas(sc.n_providers, sc.n_consumers, sc.iterations)
        cost_full = model.to_usd(gas_full)
        cost_hybrid = model.to_usd(gas_hybrid)
        rows.append(
            {
                "M": sc.n_providers,
                "N": sc.n_consumers,
                "iterations": sc.iterations,
                "gas_full": gas_full,
                "gas_hybrid": gas_hybrid,
                "cost_full_usd": cost_full,
                "cost_hybrid_usd": cost_hybrid,
                "saving_usd": cost_full - cost_hybrid,
                "saving_pct": (cost_full - cost_hybrid) / cost_full * 100.0,
            }
        )
    return pd.DataFrame(rows)
