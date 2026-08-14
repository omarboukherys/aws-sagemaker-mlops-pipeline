import pandas as pd, numpy as np

rng = np.random.default_rng(42)
N = 20000

def make(n, fraud):
    if fraud:
        return pd.DataFrame({
            "amount": rng.uniform(2000, 15000, n).round(2),
            "is_foreign": rng.choice([0, 1], n, p=[0.15, 0.85]),
            "hour": rng.integers(0, 7, n),
            "is_risky_category": rng.choice([0, 1], n, p=[0.25, 0.75]),
            "txn_last_24h": rng.integers(5, 30, n),
            "label": 1,
        })
    return pd.DataFrame({
        "amount": rng.gamma(2.0, 300, n).round(2),
        "is_foreign": rng.choice([0, 1], n, p=[0.92, 0.08]),
        "hour": rng.integers(7, 23, n),
        "is_risky_category": rng.choice([0, 1], n, p=[0.93, 0.07]),
        "txn_last_24h": rng.integers(0, 8, n),
        "label": 0,
    })

df = pd.concat([make(int(N * 0.97), False), make(int(N * 0.03), True)])
df = df.sample(frac=1, random_state=42).reset_index(drop=True)

# SageMaker XGBoost convention: label FIRST column, no header
df = df[["label", "amount", "is_foreign", "hour", "is_risky_category", "txn_last_24h"]]
split = int(len(df) * 0.8)
df[:split].to_csv("train.csv", index=False, header=False)
df[split:].to_csv("validation.csv", index=False, header=False)
print(f"train: {split} rows, validation: {len(df) - split} rows, fraud rate: {df.label.mean():.3f}")
