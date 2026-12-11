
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

tranches = pd.read_sql_query(
    "SELECT * FROM clo_tranche_analysis "
    "ORDER BY Payment_Priority", conn
)

portfolio_value = loans["Exposure_EUR"].sum()

management_fee = portfolio_value * 0.005

print("=" * 70)
print("CLO FINANCIAL STRESS TESTING")
print("=" * 70)

# 1. Define hypothetical stress scenarios

scenarios = [
    {
        "Scenario": "Base Case",
        "PD_Multiplier": 1.0,
        "Recovery_Change": 0.00,
        "Benchmark_Rate": 0.03
    },
    {
        "Scenario": "Mild Recession",
        "PD_Multiplier": 1.5,
        "Recovery_Change": -0.05,
        "Benchmark_Rate": 0.025
    },
    {
        "Scenario": "Severe Recession",
        "PD_Multiplier": 3.0,
        "Recovery_Change": -0.15,
        "Benchmark_Rate": 0.015
    },
    {
        "Scenario": "Interest Rate Shock",
        "PD_Multiplier": 1.5,
        "Recovery_Change": -0.05,
        "Benchmark_Rate": 0.06
    },
    {
        "Scenario": "Extreme Credit Crisis",
        "PD_Multiplier": 6.0,
        "Recovery_Change": -0.25,
        "Benchmark_Rate": 0.01
    }
]

scenario_results = []
tranche_results = []
sector_results = []

# 2. Run each stress scenario

for scenario in scenarios:

    name = scenario["Scenario"]

    stressed = loans.copy()

    # Adjust probability of default

    stressed["Stressed_PD"] = (
        stressed["Probability_of_Default"]
        * scenario["PD_Multiplier"]
    ).clip(0, 1)

    # Adjust recovery rates

    stressed["Stressed_Recovery"] = (
        stressed["Recovery_Rate"]
        + scenario["Recovery_Change"]
    ).clip(0, 1)

    stressed["Stressed_LGD"] = (
        1 - stressed["Stressed_Recovery"]
    )

    # Calculate stressed expected credit loss

    stressed["Stressed_Loss_EUR"] = (
        stressed["Exposure_EUR"]
        * stressed["Stressed_PD"]
        * stressed["Stressed_LGD"]
    ).round(2)

    total_loss = stressed[
        "Stressed_Loss_EUR"
    ].sum()

    loss_rate = (
        total_loss / portfolio_value * 100
    )

    # 3. Estimate interest income
    # Assume defaults occur halfway through the year
    # on average, reducing expected interest income.

    benchmark = scenario["Benchmark_Rate"]

    stressed["Coupon_Rate"] = (
        benchmark
        + stressed["Credit_Spread_bps"] / 10000
    )

    stressed["Interest_Income_EUR"] = (
        stressed["Exposure_EUR"]
        * stressed["Coupon_Rate"]
        * (1 - 0.5 * stressed["Stressed_PD"])
    )

    asset_income = stressed[
        "Interest_Income_EUR"
    ].sum()

    fee_paid = min(management_fee, asset_income)

    available_cash = max(
        0, asset_income - fee_paid
    )

    # 4. Interest payment waterfall

    capital = tranches[
        ["Tranche", "Principal_EUR", "Spread_bps"]
    ].copy()

    capital["Interest_Due_EUR"] = np.where(
        capital["Tranche"] == "Equity",
        0,
        capital["Principal_EUR"]
        * (
            benchmark
            + capital["Spread_bps"] / 10000
        )
    )

    payments = []

    for _, row in capital.iterrows():

        if row["Tranche"] == "Equity":
            payment = available_cash
        else:
            payment = min(
                available_cash,
                row["Interest_Due_EUR"]
            )

        payments.append(payment)
        available_cash -= payment

    capital["Cash_Payment_EUR"] = payments

    capital["Interest_Shortfall_EUR"] = (
        capital["Interest_Due_EUR"]
        - capital["Cash_Payment_EUR"]
    ).clip(lower=0)

    # 5. Principal loss waterfall

    capital["Allocated_Loss_EUR"] = 0.0

    remaining_loss = total_loss

    for idx in reversed(capital.index):

        absorbed = min(
            remaining_loss,
            capital.loc[idx, "Principal_EUR"]
        )

        capital.loc[
            idx, "Allocated_Loss_EUR"
        ] = absorbed

        remaining_loss -= absorbed

    capital["Remaining_Principal_EUR"] = (
        capital["Principal_EUR"]
        - capital["Allocated_Loss_EUR"]
    )

    capital["Principal_Loss_Pct"] = (
        capital["Allocated_Loss_EUR"]
        / capital["Principal_EUR"] * 100
    )

    capital["Cash_Yield_Pct"] = (
        capital["Cash_Payment_EUR"]
        / capital["Principal_EUR"] * 100
    )

    capital["Scenario"] = name

    # 6. Coverage ratios

    debt_mask = capital["Tranche"] != "Equity"

    debt_principal = capital.loc[
        debt_mask, "Principal_EUR"
    ].sum()

    debt_interest = capital.loc[
        debt_mask, "Interest_Due_EUR"
    ].sum()

    remaining_collateral = (
        portfolio_value - total_loss
    )

    oc_ratio = (
        remaining_collateral
        / debt_principal * 100
    )

    ic_ratio = (
        (asset_income - fee_paid)
        / debt_interest * 100
    )

    # 7. Equity and debt risk indicators

    equity = capital.loc[
        capital["Tranche"] == "Equity"
    ].iloc[0]

    debt_loss = capital.loc[
        debt_mask, "Allocated_Loss_EUR"
    ].sum()

    weighted_pd = np.average(
        stressed["Stressed_PD"],
        weights=stressed["Exposure_EUR"]
    )

    # 8. Reconcile calculations

    assert np.isclose(
        capital["Cash_Payment_EUR"].sum()
        + fee_paid,
        asset_income,
        atol=0.01,
        rtol=0
    )

    assert np.isclose(
        capital["Allocated_Loss_EUR"].sum()
        + remaining_loss,
        total_loss,
        atol=0.01,
        rtol=0
    )

    assert (
        capital["Remaining_Principal_EUR"] >= 0
    ).all()

    # 9. Store scenario results

    scenario_results.append({
        "Scenario": name,
        "PD_Multiplier": scenario["PD_Multiplier"],
        "Recovery_Change_Pp":
            scenario["Recovery_Change"] * 100,
        "Benchmark_Rate_Pct": benchmark * 100,
        "Weighted_PD_Pct": weighted_pd * 100,
        "Expected_Loss_EUR": total_loss,
        "Expected_Loss_Rate_Pct": loss_rate,
        "Asset_Interest_EUR": asset_income,
        "Equity_Cash_EUR": equity["Cash_Payment_EUR"],
        "Equity_Cash_Yield_Pct": equity["Cash_Yield_Pct"],
        "Equity_Loss_EUR": equity["Allocated_Loss_EUR"],
        "Equity_Remaining_EUR":
            equity["Remaining_Principal_EUR"],
        "Debt_Loss_EUR": debt_loss,
        "Debt_Interest_Shortfall_EUR":
            capital["Interest_Shortfall_EUR"].sum(),
        "OC_Ratio_Pct": oc_ratio,
        "IC_Ratio_Pct": ic_ratio
    })

    tranche_results.append(capital)

    # 10. Sector-level stress analysis

    sector = stressed.groupby(
        "Sector", as_index=False
    ).agg(
        Total_Exposure=("Exposure_EUR", "sum"),
        Stressed_Loss_EUR=("Stressed_Loss_EUR", "sum")
    )

    sector["Loss_Rate_Pct"] = (
        sector["Stressed_Loss_EUR"]
        / sector["Total_Exposure"] * 100
    )

    sector["Scenario"] = name

    sector_results.append(sector)

    print(f"\n{name.upper()}")
    print("-" * 50)

    print(f"Expected Loss: EUR {total_loss:,.2f}")
    print(f"Expected Loss Rate: {loss_rate:.2f}%")
    print(f"Equity Cash Yield: {equity['Cash_Yield_Pct']:.2f}%")
    print(f"Debt Principal Loss: EUR {debt_loss:,.2f}")
    print(f"OC Ratio: {oc_ratio:.2f}%")
    print(f"IC Ratio: {ic_ratio:.2f}%")

    print("Scenario Reconciliation: PASS")

# 11. Combine all stress testing results

summary = pd.DataFrame(scenario_results)

tranche_stress = pd.concat(
    tranche_results, ignore_index=True
)

sector_stress = pd.concat(
    sector_results, ignore_index=True
)

# 12. Display scenario comparison

print("\n" + "=" * 70)
print("STRESS TEST SCENARIO COMPARISON")
print("=" * 70)

print(summary[
    [
        "Scenario",
        "Expected_Loss_Rate_Pct",
        "Equity_Cash_Yield_Pct",
        "Debt_Loss_EUR",
        "OC_Ratio_Pct"
    ]
].round(2).to_string(index=False))

# 13. Export datasets

exports = {
    "stress_scenario_summary": summary,
    "stress_tranche_analysis": tranche_stress,
    "stress_sector_analysis": sector_stress,
    "stress_scenario_assumptions": pd.DataFrame(scenarios)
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

print("\nAll stress testing datasets exported!")
print("Financial Stress Testing Completed!")
