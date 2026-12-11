
from pathlib import Path
import pandas as pd
import numpy as np
import joblib

from sklearn.datasets import fetch_openml
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.dummy import DummyClassifier

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    brier_score_loss,
    confusion_matrix
)

base = Path(__file__).resolve().parents[1]

print("=" * 65)
print("CREDIT RISK MACHINE LEARNING ANALYSIS")
print("=" * 65)

# 1. Download historical credit data

print("\nDownloading German Credit dataset...")

credit = fetch_openml(
    data_id=31,
    as_frame=True
)

X = credit.data.copy()

y = (credit.target.astype(str) == "bad").astype(int)

print(f"Total observations: {len(X)}")
print(f"Total features: {X.shape[1]}")
print(f"Bad credit proportion: {y.mean():.2%}")

# Save original dataset

raw = X.copy()
raw["Bad_Credit"] = y

raw.to_csv(
    base / "data" / "historical_credit_data.csv",
    index=False
)

# 2. Identify numerical and categorical columns

numeric_cols = X.select_dtypes(
    include=np.number
).columns.tolist()

categorical_cols = [
    col for col in X.columns
    if col not in numeric_cols
]

# 3. Create preprocessing pipelines

numeric_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="median")),
    ("scaler", StandardScaler())
])

categorical_pipeline = Pipeline([
    ("imputer", SimpleImputer(
        strategy="most_frequent"
    )),
    ("encoder", OneHotEncoder(
        handle_unknown="ignore"
    ))
])

preprocessor = ColumnTransformer([
    ("numeric", numeric_pipeline, numeric_cols),
    ("categorical", categorical_pipeline,
     categorical_cols)
])

# 4. Split training and testing datasets

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print(f"\nTraining observations: {len(X_train)}")
print(f"Testing observations: {len(X_test)}")

# 5. Define machine learning models

models = {
    "Baseline": DummyClassifier(
        strategy="prior"
    ),

    "Logistic Regression": LogisticRegression(
        max_iter=2000,
        random_state=42
    ),

    "Random Forest": RandomForestClassifier(
        n_estimators=300,
        max_depth=6,
        min_samples_leaf=5,
        random_state=42
    )
}

results = []
predictions = []

# 6. Train and evaluate models

for name, model in models.items():

    pipeline = Pipeline([
        ("preprocessing", preprocessor),
        ("model", model)
    ])

    pipeline.fit(X_train, y_train)

    predicted = pipeline.predict(X_test)

    probabilities = pipeline.predict_proba(
        X_test
    )[:, 1]

    tn, fp, fn, tp = confusion_matrix(
        y_test, predicted, labels=[0, 1]
    ).ravel()

    metrics = {
        "Model": name,
        "Accuracy": accuracy_score(
            y_test, predicted
        ),
        "Precision": precision_score(
            y_test, predicted, zero_division=0
        ),
        "Recall": recall_score(
            y_test, predicted, zero_division=0
        ),
        "F1_Score": f1_score(
            y_test, predicted, zero_division=0
        ),
        "ROC_AUC": roc_auc_score(
            y_test, probabilities
        ),
        "Brier_Score": brier_score_loss(
            y_test, probabilities
        ),
        "True_Negatives": tn,
        "False_Positives": fp,
        "False_Negatives": fn,
        "True_Positives": tp
    }

    results.append(metrics)

    prediction_df = pd.DataFrame({
        "Observation_ID": X_test.index,
        "Model": name,
        "Actual_Bad_Credit": y_test.to_numpy(),
        "Predicted_Bad_Credit": predicted,
        "Bad_Credit_Probability": probabilities
    })

    predictions.append(prediction_df)

    filename = name.lower().replace(" ", "_")

    joblib.dump(
        pipeline,
        base / "models" / f"{filename}.joblib"
    )

# 7. Compare model performance

results_df = pd.DataFrame(results)

print("\nMODEL PERFORMANCE COMPARISON")

print(
    results_df.round(4).to_string(index=False)
)

# 8. Export model evaluation results

results_df.to_csv(
    base / "outputs" / "credit_model_performance.csv",
    index=False
)

pd.concat(
    predictions,
    ignore_index=True
).to_csv(
    base / "outputs" / "credit_risk_predictions.csv",
    index=False
)

print("\nAll models trained successfully!")
print("Model evaluation datasets exported.")
print("Credit Risk Machine Learning Completed!")
