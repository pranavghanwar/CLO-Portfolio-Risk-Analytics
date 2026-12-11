
from pathlib import Path
import sqlite3
import pandas as pd

# Project paths
base = Path(__file__).resolve().parents[1]

data_path = base / "data" / "clo_portfolio_validated.csv"
db_path = base / "database" / "clo_investment.db"

# Load validated portfolio
df = pd.read_csv(data_path)

# Connect to SQLite database
conn = sqlite3.connect(db_path)

# Create portfolio table
df.to_sql(
    "corporate_loans",
    conn,
    if_exists="replace",
    index=False
)

# Create database indexes
conn.execute("""
CREATE UNIQUE INDEX IF NOT EXISTS idx_loan_id
ON corporate_loans (Loan_ID)
""")

conn.execute("""
CREATE INDEX IF NOT EXISTS idx_sector
ON corporate_loans (Sector)
""")

conn.execute("""
CREATE INDEX IF NOT EXISTS idx_rating
ON corporate_loans (Credit_Rating)
""")

# Create portfolio summary view
conn.execute("""
CREATE VIEW IF NOT EXISTS portfolio_summary AS
SELECT
    COUNT(*) AS Total_Loans,
    SUM(Exposure_EUR) AS Total_Exposure,
    SUM(Expected_Loss_EUR) AS Total_Expected_Loss,
    SUM(Expected_Loss_EUR) * 100.0 /
        SUM(Exposure_EUR) AS Expected_Loss_Rate_Pct,
    SUM(Probability_of_Default * Exposure_EUR) * 100.0 /
        SUM(Exposure_EUR) AS Weighted_PD_Pct,
    SUM(Credit_Spread_bps * Exposure_EUR) /
        SUM(Exposure_EUR) AS Weighted_Spread_bps
FROM corporate_loans
""")

# Create sector risk view
conn.execute("""
CREATE VIEW IF NOT EXISTS sector_risk AS
SELECT
    Sector,
    COUNT(*) AS Loan_Count,
    SUM(Exposure_EUR) AS Total_Exposure,
    SUM(Expected_Loss_EUR) AS Expected_Loss,
    SUM(Expected_Loss_EUR) * 100.0 /
        SUM(Exposure_EUR) AS Loss_Rate_Pct
FROM corporate_loans
GROUP BY Sector
""")

# Create credit rating view
conn.execute("""
CREATE VIEW IF NOT EXISTS rating_analysis AS
SELECT
    Credit_Rating,
    COUNT(*) AS Loan_Count,
    SUM(Exposure_EUR) AS Total_Exposure,
    SUM(Expected_Loss_EUR) AS Expected_Loss
FROM corporate_loans
GROUP BY Credit_Rating
""")

conn.commit()

# Verify database
print("=" * 60)
print("CLO INVESTMENT DATABASE CREATED SUCCESSFULLY")
print("=" * 60)

objects = pd.read_sql_query("""
SELECT name, type
FROM sqlite_master
WHERE type IN ('table', 'view')
ORDER BY type, name
""", conn)

print("\nDATABASE OBJECTS")
print(objects.to_string(index=False))

summary = pd.read_sql_query(
    "SELECT * FROM portfolio_summary",
    conn
)

print("\nPORTFOLIO SUMMARY")
print(summary.to_string(index=False))

print("\nSECTOR RISK ANALYSIS")

sector = pd.read_sql_query("""
SELECT *
FROM sector_risk
ORDER BY Expected_Loss DESC
""", conn)

print(sector.to_string(index=False))

# Export summary files for Power BI
summary.to_csv(
    base / "outputs" / "portfolio_summary.csv",
    index=False
)

sector.to_csv(
    base / "outputs" / "sector_risk.csv",
    index=False
)

rating = pd.read_sql_query(
    "SELECT * FROM rating_analysis",
    conn
)

rating.to_csv(
    base / "outputs" / "rating_analysis.csv",
    index=False
)

# Reconcile database with original dataset
assert int(summary.loc[0, "Total_Loans"]) == len(df)

assert abs(
    summary.loc[0, "Total_Exposure"]
    - df["Exposure_EUR"].sum()
) < 0.01

assert abs(
    summary.loc[0, "Total_Expected_Loss"]
    - df["Expected_Loss_EUR"].sum()
) < 0.01

print("\nDatabase reconciliation: PASS")
print("Power BI summary files exported successfully.")
print(f"Database location: {db_path}")

conn.close()
