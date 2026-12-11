
from pathlib import Path
import pandas as pd
import numpy as np

rng = np.random.default_rng(42)

n_loans = 200
portfolio_value = 100_000_000

sectors = [
    "Technology", "Healthcare", "Consumer Goods",
    "Industrials", "Energy", "Financial Services",
    "Telecommunications", "Retail"
]

ratings = ["BB", "B", "CCC"]

pd_mapping = {
    "BB": 0.01,
    "B": 0.03,
    "CCC": 0.10
}

exposure = rng.uniform(100000, 1000000, n_loans)
exposure = exposure / exposure.sum() * portfolio_value

df = pd.DataFrame({
    "Loan_ID": [f"LOAN_{i:03d}" for i in range(1, n_loans + 1)],
    "Borrower": [f"Company_{i:03d}" for i in range(1, n_loans + 1)],
    "Sector": rng.choice(sectors, n_loans),
    "Credit_Rating": rng.choice(
        ratings, n_loans, p=[0.30, 0.55, 0.15]
    ),
    "Exposure_EUR": exposure.round(2),
    "Credit_Spread_bps": rng.integers(250, 650, n_loans),
    "Recovery_Rate": rng.uniform(0.30, 0.70, n_loans).round(4),
    "Maturity_Years": rng.integers(2, 8, n_loans)
})

df.loc[0, "Exposure_EUR"] += round(
    portfolio_value - df["Exposure_EUR"].sum(), 2
)

df["Probability_of_Default"] = df["Credit_Rating"].map(pd_mapping)

df["Loss_Given_Default"] = 1 - df["Recovery_Rate"]

df["Expected_Loss_EUR"] = (
    df["Exposure_EUR"]
    * df["Probability_of_Default"]
    * df["Loss_Given_Default"]
).round(2)

df["Data_Source"] = "Synthetic"

output = Path(__file__).resolve().parents[1] / "data" / "clo_portfolio.csv"

df.to_csv(output, index=False)

print("CLO Portfolio Dataset Created Successfully!")
print(f"Total Loans: {len(df)}")
print(f"Portfolio Value: EUR {df['Exposure_EUR'].sum():,.2f}")
print(f"Expected Loss: EUR {df['Expected_Loss_EUR'].sum():,.2f}")
print(df.head())
