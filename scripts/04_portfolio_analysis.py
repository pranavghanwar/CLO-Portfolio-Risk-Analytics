
from pathlib import Path
import sqlite3
import pandas as pd
import numpy as np

base = Path(__file__).resolve().parents[1]

conn = sqlite3.connect(
    base / "database" / "clo_investment.db"
)

df = pd.read_sql_query(
    "SELECT * FROM corporate_loans", conn
)

total_exposure = df["Exposure_EUR"].sum()
total_loss = df["Expected_Loss_EUR"].sum()

print("=" * 65)
print("ADVANCED CLO PORTFOLIO RISK ANALYSIS")
print("=" * 65)

# 1. Individual loan risk metrics

df["Exposure_Weight_Pct"] = (
    df["Exposure_EUR"] / total_exposure * 100
)

df["Expected_Loss_Rate_Pct"] = (
    df["Expected_Loss_EUR"] /
    df["Exposure_EUR"] * 100
)

df["Loss_Contribution_Pct"] = (
    df["Expected_Loss_EUR"] / total_loss * 100
)

# Illustrative annual gross credit spread income

df["Annual_Spread_Income_EUR"] = (
    df["Exposure_EUR"] *
    df["Credit_Spread_bps"] / 10000
)

# Illustrative risk classification

df["Risk_Category"] = np.select(
    [
        df["Credit_Rating"] == "CCC",
        df["Credit_Rating"] == "B"
    ],
    ["High", "Medium"],
    default="Low"
)

# 2. Top 10 borrowers by expected loss

top_risk = df.nlargest(
    10, "Expected_Loss_EUR"
)

print("\nTOP 10 BORROWERS BY EXPECTED LOSS")

print(top_risk[
    [
        "Borrower",
        "Sector",
        "Credit_Rating",
        "Exposure_EUR",
        "Expected_Loss_EUR"
    ]
].to_string(index=False))

# 3. Credit rating analysis

rating = df.groupby(
    "Credit_Rating", as_index=False
).agg(
    Loan_Count=("Loan_ID", "count"),
    Total_Exposure=("Exposure_EUR", "sum"),
    Expected_Loss=("Expected_Loss_EUR", "sum")
)

rating["Exposure_Pct"] = (
    rating["Total_Exposure"] /
    total_exposure * 100
)

rating["Loss_Rate_Pct"] = (
    rating["Expected_Loss"] /
    rating["Total_Exposure"] * 100
)

print("\nCREDIT RATING EXPOSURE")
print(rating.round(2).to_string(index=False))

# 4. Sector concentration analysis

sector = df.groupby(
    "Sector", as_index=False
).agg(
    Loan_Count=("Loan_ID", "count"),
    Total_Exposure=("Exposure_EUR", "sum"),
    Expected_Loss=("Expected_Loss_EUR", "sum")
)

sector["Exposure_Pct"] = (
    sector["Total_Exposure"] /
    total_exposure * 100
)

sector["Loss_Rate_Pct"] = (
    sector["Expected_Loss"] /
    sector["Total_Exposure"] * 100
)

sector["Loss_Contribution_Pct"] = (
    sector["Expected_Loss"] /
    total_loss * 100
)

sector = sector.sort_values(
    "Exposure_Pct", ascending=False
)

# Herfindahl-Hirschman Index

sector_hhi = (
    sector["Exposure_Pct"] ** 2
).sum()

borrower_weights = (
    df.groupby("Borrower")["Exposure_EUR"].sum()
    / total_exposure * 100
)

borrower_hhi = (borrower_weights ** 2).sum()

top_10_exposure = (
    borrower_weights.nlargest(10).sum()
)

print("\nPORTFOLIO CONCENTRATION")

print(f"Sector HHI: {sector_hhi:.2f}")
print(f"Borrower HHI: {borrower_hhi:.2f}")
print(f"Top 10 Borrower Exposure: {top_10_exposure:.2f}%")

# 5. Weighted average maturity

wam = np.average(
    df["Maturity_Years"],
    weights=df["Exposure_EUR"]
)

# 6. CCC-rated loan exposure

ccc_exposure = df.loc[
    df["Credit_Rating"] == "CCC",
    "Exposure_EUR"
].sum()

ccc_pct = ccc_exposure / total_exposure * 100

# 7. Simplified spread income analysis

spread_income = df[
    "Annual_Spread_Income_EUR"
].sum()

risk_adjusted_spread_income = (
    spread_income - total_loss
)

print("\nINVESTMENT PERFORMANCE INDICATORS")

print(f"Weighted Average Maturity: {wam:.2f} years")
print(f"CCC Exposure: EUR {ccc_exposure:,.2f}")
print(f"CCC Exposure Percentage: {ccc_pct:.2f}%")
print(f"Annual Gross Spread Income: EUR {spread_income:,.2f}")

print(
    f"Spread Income Less Expected Loss: "
    f"EUR {risk_adjusted_spread_income:,.2f}"
)

# 8. Create portfolio KPI dataset

kpis = pd.DataFrame({
    "Metric": [
        "Total Portfolio Exposure",
        "Total Expected Loss",
        "Expected Loss Rate Pct",
        "Weighted Average Maturity",
        "CCC Exposure Pct",
        "Sector HHI",
        "Borrower HHI",
        "Top 10 Borrower Exposure Pct",
        "Annual Gross Spread Income",
        "Spread Income Less Expected Loss"
    ],
    "Value": [
        total_exposure,
        total_loss,
        total_loss / total_exposure * 100,
        wam,
        ccc_pct,
        sector_hhi,
        borrower_hhi,
        top_10_exposure,
        spread_income,
        risk_adjusted_spread_income
    ]
})

# 9. Export datasets for Power BI

exports = {
    "loan_risk_analysis": df,
    "top_10_risky_borrowers": top_risk,
    "credit_rating_exposure": rating,
    "sector_concentration": sector,
    "investment_kpis": kpis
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

print("\nAll analytical datasets exported successfully!")
print("Advanced Portfolio Analysis Completed!")
