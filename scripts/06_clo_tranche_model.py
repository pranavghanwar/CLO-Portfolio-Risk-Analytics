
from pathlib import Path
import sqlite3
import pandas as pd
import numpy as np

base = Path(__file__).resolve().parents[1]

conn = sqlite3.connect(
    base / "database" / "clo_investment.db"
)

loans = pd.read_sql_query(
    "SELECT * FROM corporate_loans", conn
)

print("=" * 65)
print("CLO TRANCHE AND CASH FLOW ANALYSIS")
print("=" * 65)

# 1. Portfolio assumptions

portfolio_value = loans["Exposure_EUR"].sum()

benchmark_rate = 0.03
management_fee_rate = 0.005

expected_loss = loans["Expected_Loss_EUR"].sum()

# 2. Define illustrative CLO capital structure

tranches = pd.DataFrame({
    "Tranche": ["AAA", "AA", "A", "BBB", "BB", "Equity"],
    "Allocation_Pct": [60, 10, 8, 6, 6, 10],
    "Spread_bps": [150, 200, 275, 350, 600, 0],
    "Payment_Priority": [1, 2, 3, 4, 5, 6]
})

tranches["Principal_EUR"] = (
    portfolio_value *
    tranches["Allocation_Pct"] / 100
)

debt_mask = tranches["Tranche"] != "Equity"

tranches["Coupon_Rate"] = np.where(
    debt_mask,
    benchmark_rate + tranches["Spread_bps"] / 10000,
    0
)

tranches["Annual_Interest_Due_EUR"] = (
    tranches["Principal_EUR"] *
    tranches["Coupon_Rate"]
)

assert np.isclose(
    tranches["Principal_EUR"].sum(),
    portfolio_value
)

# 3. Estimate annual asset interest income

loans["Asset_Coupon_Rate"] = (
    benchmark_rate +
    loans["Credit_Spread_bps"] / 10000
)

loans["Annual_Interest_Income_EUR"] = (
    loans["Exposure_EUR"] *
    loans["Asset_Coupon_Rate"]
)

asset_income = loans[
    "Annual_Interest_Income_EUR"
].sum()

management_fee = (
    portfolio_value * management_fee_rate
)

available_cash = max(
    0, asset_income - management_fee
)

# 4. Simplified interest payment waterfall

payments = []

for _, row in tranches.iterrows():

    if row["Tranche"] == "Equity":
        payment = available_cash
    else:
        payment = min(
            available_cash,
            row["Annual_Interest_Due_EUR"]
        )

    payments.append(payment)
    available_cash -= payment

tranches["Annual_Cash_Payment_EUR"] = payments

tranches["Interest_Shortfall_EUR"] = (
    tranches["Annual_Interest_Due_EUR"] -
    tranches["Annual_Cash_Payment_EUR"]
).clip(lower=0)

tranches["Cash_Yield_Pct"] = (
    tranches["Annual_Cash_Payment_EUR"] /
    tranches["Principal_EUR"] * 100
)

# 5. Allocate expected principal loss
# Equity absorbs losses first

remaining_loss = expected_loss

tranches["Allocated_Loss_EUR"] = 0.0

for idx in reversed(tranches.index):

    absorbed_loss = min(
        remaining_loss,
        tranches.loc[idx, "Principal_EUR"]
    )

    tranches.loc[
        idx, "Allocated_Loss_EUR"
    ] = absorbed_loss

    remaining_loss -= absorbed_loss

tranches["Remaining_Principal_EUR"] = (
    tranches["Principal_EUR"] -
    tranches["Allocated_Loss_EUR"]
)

tranches["Principal_Loss_Pct"] = (
    tranches["Allocated_Loss_EUR"] /
    tranches["Principal_EUR"] * 100
)

# 6. Simplified coverage ratios

debt = tranches.loc[debt_mask].copy()

debt["Cumulative_Debt_EUR"] = (
    debt["Principal_EUR"].cumsum()
)

debt["Cumulative_Interest_EUR"] = (
    debt["Annual_Interest_Due_EUR"].cumsum()
)

adjusted_collateral = (
    portfolio_value - expected_loss
)

debt["OC_Ratio_Pct"] = (
    portfolio_value /
    debt["Cumulative_Debt_EUR"] * 100
)

debt["Stressed_OC_Ratio_Pct"] = (
    adjusted_collateral /
    debt["Cumulative_Debt_EUR"] * 100
)

debt["IC_Ratio_Pct"] = (
    (asset_income - management_fee) /
    debt["Cumulative_Interest_EUR"] * 100
)

# 7. Calculate equity cash flow indicators

equity = tranches.loc[
    tranches["Tranche"] == "Equity"
].iloc[0]

equity_cash = equity["Annual_Cash_Payment_EUR"]

equity_principal = equity["Principal_EUR"]

equity_cash_yield = (
    equity_cash / equity_principal * 100
)

equity_net_loss_proxy = (
    equity_cash -
    equity["Allocated_Loss_EUR"]
)

# 8. Display results

print("\nCLO CAPITAL STRUCTURE")

print(tranches[
    [
        "Tranche",
        "Principal_EUR",
        "Annual_Cash_Payment_EUR",
        "Allocated_Loss_EUR",
        "Cash_Yield_Pct"
    ]
].round(2).to_string(index=False))

print("\nANNUAL CASH FLOW SUMMARY")

print(f"Portfolio Value: EUR {portfolio_value:,.2f}")
print(f"Benchmark Rate: {benchmark_rate:.2%}")
print(f"Gross Asset Interest: EUR {asset_income:,.2f}")
print(f"Management Fees: EUR {management_fee:,.2f}")

debt_interest = debt[
    "Annual_Interest_Due_EUR"
].sum()

print(f"Debt Interest Due: EUR {debt_interest:,.2f}")
print(f"Residual Equity Cash: EUR {equity_cash:,.2f}")
print(f"Equity Cash Yield: {equity_cash_yield:.2f}%")

print(
    f"Equity Cash Less Allocated Loss: "
    f"EUR {equity_net_loss_proxy:,.2f}"
)

print("\nCLO COVERAGE RATIOS")

print(debt[
    [
        "Tranche",
        "OC_Ratio_Pct",
        "Stressed_OC_Ratio_Pct",
        "IC_Ratio_Pct"
    ]
].round(2).to_string(index=False))

# 9. Reconcile model calculations

assert np.isclose(
    tranches["Annual_Cash_Payment_EUR"].sum()
    + management_fee,
    asset_income,
    atol=0.01,
    rtol=0
)

assert np.isclose(
    tranches["Allocated_Loss_EUR"].sum()
    + remaining_loss,
    expected_loss,
    atol=0.01,
    rtol=0
)

assert (
    tranches["Remaining_Principal_EUR"] >= 0
).all()

print("\nCash Flow Reconciliation: PASS")
print("Principal Loss Reconciliation: PASS")

# 10. Export datasets for Power BI

summary = pd.DataFrame({
    "Metric": [
        "Portfolio Value",
        "Benchmark Rate Pct",
        "Gross Asset Interest",
        "Management Fees",
        "Debt Interest Due",
        "Residual Equity Cash",
        "Equity Cash Yield Pct",
        "Expected Portfolio Loss",
        "Equity Cash Less Allocated Loss"
    ],
    "Value": [
        portfolio_value,
        benchmark_rate * 100,
        asset_income,
        management_fee,
        debt_interest,
        equity_cash,
        equity_cash_yield,
        expected_loss,
        equity_net_loss_proxy
    ]
})

exports = {
    "clo_tranche_analysis": tranches,
    "clo_coverage_ratios": debt,
    "clo_cashflow_summary": summary
}

for name, table in exports.items():

    table.to_csv(
        base / "outputs" / f"{name}.csv",
        index=False
    )

    table.to_sql(
        name,
        conn,
        if_exists="replace",
        index=False
    )

conn.close()

print("\nAll CLO modelling datasets exported!")
print("CLO Tranche Modelling Completed!")
