import warnings
warnings.filterwarnings("ignore", category=RuntimeWarning)
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sqlalchemy import create_engine
from sklearn.model_selection import train_test_split
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.inspection import permutation_importance
from sklearn.metrics import precision_score, recall_score, f1_score

engine = create_engine("postgresql://localhost/credit_default")
df = pd.read_sql("SELECT * FROM features", engine)
for col in ["utilization_1", "avg_bill", "pay_to_bill_ratio"]:
    df[col] = df[col].astype(float)

y = df["default_next_month"]
X = df.drop(columns=["id", "default_next_month"])
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42
)
cap = X_train["pay_to_bill_ratio"].quantile(0.99)
for part in (X_train, X_test):
    part["pay_to_bill_ratio"] = part["pay_to_bill_ratio"].fillna(0).clip(upper=cap)

model = GradientBoostingClassifier(random_state=42).fit(X_train, y_train)
prob = model.predict_proba(X_test)[:, 1]

rows = []
for t in [0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.50]:
    pred = (prob >= t).astype(int)
    rows.append({
        "threshold": t,
        "flagged_pct": round(100 * pred.mean(), 1),
        "recall": round(recall_score(y_test, pred), 3),
        "precision": round(precision_score(y_test, pred), 3),
        "f1": round(f1_score(y_test, pred), 3),
    })
print(pd.DataFrame(rows).to_string(index=False))

imp = permutation_importance(
    model, X_test, y_test, scoring="roc_auc", n_repeats=5, random_state=42
)
imp_df = (pd.DataFrame({"feature": X_test.columns, "auc_drop": imp.importances_mean})
          .sort_values("auc_drop", ascending=False).head(10))
print()
print(imp_df.round(4).to_string(index=False))

plt.figure(figsize=(7, 5))
plt.barh(imp_df["feature"][::-1], imp_df["auc_drop"][::-1])
plt.xlabel("Drop in ROC-AUC when the feature is shuffled")
plt.title("Top 10 features, gradient boosting")
plt.tight_layout()
plt.savefig("images/feature_importance.png", dpi=150)
