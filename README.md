# CLO Portfolio & Credit Risk Intelligence

## Project Overview

An end-to-end financial analytics project designed to demonstrate corporate credit risk assessment, structured credit modelling, portfolio monitoring and financial stress testing.

The project analyses a synthetic €100 million corporate loan portfolio consisting of 200 borrowers, combining Python, SQL, machine learning and Power BI to generate investment and risk management insights.

## Project Objectives

- Analyse corporate loan portfolio performance.
- Identify high-risk borrowers and sector concentrations.
- Calculate expected credit losses and default risk.
- Demonstrate machine learning for credit classification.
- Model CLO tranche structures and cash flow allocation.
- Evaluate portfolio resilience under adverse economic scenarios.
- Develop interactive investment risk dashboards.

## Technology Stack

- Python
- Pandas and NumPy
- SQL and SQLite
- Scikit-learn
- Power BI
- DAX and Power Query
- Matplotlib
- Visual Studio Code
- GitHub

## Portfolio Key Performance Indicators

| Metric | Result |
|---|---:|
| Total Portfolio Exposure | €100,000,000 |
| Total Corporate Loans | 200 |
| Expected Credit Loss | €1,757,824 |
| Expected Loss Rate | 1.76% |
| Weighted Probability of Default | 3.47% |
| Weighted Average Credit Spread | 458.97 bps |
| Weighted Recovery Rate | 49.86% |
| Weighted Average Maturity | 4.49 years |
| Annual Gross Spread Income | €4,589,680 |
| Data Validation Checks | 12/12 Passed |

## Project Methodology

### 1. Portfolio Generation and Data Validation

Generated a synthetic corporate loan portfolio across eight industry sectors, incorporating credit ratings, loan exposures, default probabilities, recovery rates and credit spreads.

Performed 12 data quality and financial consistency checks.

### 2. SQL Database Development

Developed a SQLite database with analytical tables and SQL views supporting portfolio monitoring, sector analysis, credit rating assessment and borrower-level risk analysis.

### 3. Credit Risk Analytics

Calculated expected credit losses using:

Expected Loss = Exposure at Default × Probability of Default × Loss Given Default

Analysed borrower risk, sector concentration, credit rating exposure and expected loss contributions.

### 4. Machine Learning

Evaluated three credit classification models using the historical German Credit dataset.

| Model | Accuracy | ROC-AUC |
|---|---:|---:|
| Baseline | 70.0% | 0.5000 |
| Logistic Regression | 78.0% | 0.8040 |
| Random Forest | 75.5% | 0.8044 |

Logistic Regression provided a stronger balance of classification performance and recall at the selected decision threshold.

The historical consumer credit dataset is separate from the synthetic corporate loan portfolio. Model predictions were not used as corporate default probabilities.

### 5. CLO Tranche Modelling

Developed an illustrative €100 million CLO capital structure.

| Tranche | Capital Allocation |
|---|---:|
| AAA | €60M |
| AA | €10M |
| A | €8M |
| BBB | €6M |
| BB | €6M |
| Equity | €10M |

Implemented simplified interest payment waterfalls, junior-first loss allocation, cash yield calculations and collateral coverage analysis.

### 6. Financial Stress Testing

Simulated five hypothetical economic scenarios by adjusting default probabilities, recovery rates and benchmark interest rates.

| Scenario | Expected Loss | Loss Rate | OC Ratio |
|---|---:|---:|---:|
| Base Case | €1.76M | 1.76% | 109.16% |
| Mild Recession | €2.90M | 2.90% | 107.89% |
| Severe Recession | €6.83M | 6.83% | 103.52% |
| Interest Rate Shock | €2.90M | 2.90% | 107.89% |
| Extreme Credit Crisis | €15.75M | 15.75% | 93.61% |

## Key Financial Findings

- CCC-rated borrowers represent 14.14% of portfolio exposure but approximately 41.45% of expected credit losses.
- Healthcare generates the highest absolute expected sector loss.
- Financial Services has the highest expected sector loss rate.
- Technology demonstrates the lowest expected sector loss rate.
- Extreme crisis assumptions increase expected losses approximately ninefold compared with the base case.
- Under the simplified extreme crisis loss allocation, equity capital is exhausted and €5.75 million in losses is allocated to junior debt.

## Power BI Dashboard

The interactive dashboard consists of three analytical pages:

### Page 1: Investment Overview

Portfolio exposure, expected losses, credit ratings, sector diversification and investment KPIs.

### Page 2: Credit Risk Intelligence

High-risk borrowers, credit rating analysis, expected loss contributions and machine learning performance.

### Page 3: Stress Testing & Scenario Analysis

Economic scenario comparisons, expected credit losses, overcollateralisation ratios and financial risk insights.

## Repository Structure

- scripts/ — Python development and financial modelling
- data/ — Synthetic portfolio datasets
- database/ — SQLite investment database
- outputs/ — Analytical results and financial metrics
- dashboards/ — Power BI dashboard and PDF report
- requirements.txt — Python dependencies

## Installation and Execution

Install the project dependencies:

```bash
pip install -r requirements.txt
```

Run the Python scripts sequentially from the project root:

```bash
python scripts/01_generate_portfolio.py
python scripts/02_validate_portfolio.py
python scripts/03_create_database.py
python scripts/04_portfolio_analysis.py
python scripts/05_credit_risk_model.py
python scripts/06_clo_tranche_model.py
python scripts/07_stress_testing.py
```

Create the required output and models directories if they are missing. Internet access is required to retrieve the historical credit dataset. Dependency versions are not currently pinned.

## Data Sources

- Synthetic corporate loan portfolio generated using Python.
- UCI German Credit Dataset:
  https://archive.ics.uci.edu/dataset/144/statlog+german+credit+data
- OpenML German Credit Dataset:
  https://www.openml.org/d/31

## Model Limitations

This project is an independent educational and professional portfolio demonstration.

The corporate loan data, default probabilities, credit ratings and stress scenarios are synthetic or illustrative. They do not represent actual investment holdings or market-calibrated forecasts.

The CLO model uses simplified deterministic loss allocation and does not implement full contractual cash flow waterfalls, coverage-trigger diversions or correlated default simulations.

The historical consumer credit model is not validated for corporate CLO default prediction.

## Business Applications

- Investment portfolio analytics
- Corporate credit risk assessment
- Structured credit research
- Portfolio risk monitoring
- Investment reporting
- Financial scenario analysis
- Data-driven investment intelligence

## Author

**Pranav Ghanwar**

MSc Data Science | University of Roehampton, London

Interests: Data Analytics, Financial Analytics, Credit Risk and Investment Intelligence

- LinkedIn: https://www.linkedin.com/in/pranavghanwar
- GitHub: https://github.com/pranavghanwar
