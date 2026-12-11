
from pathlib import Path
import pandas as pd
import numpy as np

# Project paths
base = Path(__file__).resolve().parents[1]
file_path = base / "data" / "clo_portfolio.csv"

# Load portfolio
df = pd.read_csv(file_path)

print("=" * 55)
print("CLO PORTFOLIO - DATA QUALITY REPORT")
print("=" * 55)

# Recalculate expected credit loss
calculated_loss = (
    df["Exposure_EUR"]
    * df["Probability_of_Default"]
    * df["Loss_Given_Default"]
).round(2)

# Validate financial data
checks = {
    "Correct loan count": len(df) == 200,
    "No missing values": df.isnull().sum().sum() == 0,
    "Unique loan IDs": df["Loan_ID"].is_unique,
    "No duplicate rows": df.duplicated().sum() == 0,
    "Positive loan exposures": (df["Exposure_EUR"] > 0).all(),
    "Valid credit ratings": df["Credit_Rating"].isin(
        ["BB", "B", "CCC"]
    ).all(),
    "Valid default probabilities": df[
        "Probability_of_Default"
    ].between(0, 1).all(),
    "Valid recovery rates": df[
        "Recovery_Rate"
    ].between(0, 1).all(),
    "Valid loss given default": np.allclose(
        df["Loss_Given_Default"],
        1 - df["Recovery_Rate"]
    ),
    "Correct expected loss calculations": np.allclose(
        df["Expected_Loss_EUR"],
        calculated_loss,
        atol=0.01,
        rtol=0
    ),
    "Portfolio equals EUR 100 million": np.isclose(
        df["Exposure_EUR"].sum(),
        100_000_000,
        atol=0.01,
        rtol=0
    ),
    "Synthetic data correctly labelled": (
        df["Data_Source"] == "Synthetic"
    ).all()
}

# Display validation results
for check, result in checks.items():
    status = "PASS" if result else "FAIL"
    print(f"{check}: {status}")

# Financial summary
exposure = df["Exposure_EUR"].sum()
expected_loss = df["Expected_Loss_EUR"].sum()

weighted_pd = np.average(
    df["Probability_of_Default"],
    weights=df["Exposure_EUR"]
)

weighted_spread = np.average(
    df["Credit_Spread_bps"],
    weights=df["Exposure_EUR"]
)

weighted_recovery = np.average(
    df["Recovery_Rate"],
    weights=df["Exposure_EUR"]
)

print("\nFINANCIAL PORTFOLIO SUMMARY")
print("-" * 55)

print(f"Total Exposure: EUR {exposure:,.2f}")
print(f"Expected Loss: EUR {expected_loss:,.2f}")
print(f"Expected Loss Rate: {expected_loss/exposure:.2%}")
print(f"Weighted Average PD: {weighted_pd:.2%}")
print(f"Weighted Average Spread: {weighted_spread:.2f} bps")
print(f"Weighted Average Recovery: {weighted_recovery:.2%}")

# Export data quality report
report = pd.DataFrame({
    "Validation_Check": list(checks.keys()),
    "Status": [
        "PASS" if result else "FAIL"
        for result in checks.values()
    ]
})

report.to_csv(
    base / "outputs" / "data_quality_report.csv",
    index=False
)

# Save validated portfolio
if all(checks.values()):
    df.to_csv(
        base / "data" / "clo_portfolio_validated.csv",
        index=False
    )
    print("\nAll validation checks passed!")
    print("Validated portfolio saved successfully.")
else:
    print("\nValidation failed. Review the report.")

print(f"Checks Passed: {sum(checks.values())}/{len(checks)}")
