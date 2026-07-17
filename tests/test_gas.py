"""Kiểm thử mô hình chi phí Gas Hybrid vs Full On-chain."""

from __future__ import annotations

import pytest

from stackelberg import GasModel, GasScenario, gas_cost_table


def test_usd_conversion():
    """1,000,000 gas ở 30 Gwei với ETH = $3000 ⇒ 0.03 ETH = $90."""
    assert GasModel().to_usd(1_000_000) == pytest.approx(90.0)


def test_hybrid_gas_independent_of_iterations():
    """Đây là luận điểm trung tâm của kiến trúc lai: on-chain không lặp."""
    model = GasModel()
    assert model.hybrid_gas(5, 20, iterations=10) == model.hybrid_gas(5, 20, iterations=1000)


def test_hybrid_gas_independent_of_provider_count():
    model = GasModel()
    assert model.hybrid_gas(3, 20, 60) == model.hybrid_gas(30, 20, 60)


def test_full_onchain_gas_grows_with_iterations():
    model = GasModel()
    assert model.full_onchain_gas(5, 20, 100) > model.full_onchain_gas(5, 20, 50)


def test_hybrid_cheaper_on_every_scenario():
    df = gas_cost_table()
    assert (df["cost_hybrid_usd"] < df["cost_full_usd"]).all()


def test_saving_percentage_is_consistent():
    df = gas_cost_table()
    expected = (df["cost_full_usd"] - df["cost_hybrid_usd"]) / df["cost_full_usd"] * 100
    assert df["saving_pct"].sub(expected).abs().max() == pytest.approx(0.0)


def test_mean_saving_exceeds_ninety_percent():
    """Tuyên bố của nghiên cứu: kiến trúc lai tiết kiệm > 90% chi phí Gas."""
    assert gas_cost_table()["saving_pct"].mean() > 90.0


def test_table_has_one_row_per_scenario():
    scenarios = (GasScenario(2, 5, 30), GasScenario(4, 10, 40))
    assert len(gas_cost_table(scenarios)) == 2


def test_custom_gas_price_scales_costs_linearly():
    cheap = gas_cost_table(model=GasModel(gas_price_gwei=10.0))
    pricey = gas_cost_table(model=GasModel(gas_price_gwei=30.0))
    assert pricey["cost_full_usd"].iloc[0] == pytest.approx(cheap["cost_full_usd"].iloc[0] * 3)
    # Tỉ lệ tiết kiệm là đại lượng tương đối nên không đổi theo đơn giá gas.
    assert pricey["saving_pct"].iloc[0] == pytest.approx(cheap["saving_pct"].iloc[0])
