import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sqlalchemy import create_engine
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import roc_auc_score, average_precision_score, recall_score, precision_score, roc_curve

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

models = {
    "Logistic regression": make_pipeline(
        StandardScaler(), LogisticRegression(max_iter=1000, class_weight="balanced")
    ),
    "Gradient boosting": GradientBoostingClassifier(random_state=42),
}

print("Train rows:", len(X_train), "| Test rows:", len(X_test))
print("Default rate train/test:", round(y_train.mean(), 4), round(y_test.mean(), 4))
print("Always-predict-no-default accuracy:", round(1 - y_test.mean(), 4))
print("pay_1 alone, ROC-AUC:", round(roc_auc_score(y_test, X_test["pay_1"]), 3))

plt.figure(figsize=(6, 5))
for name, model in models.items():
    model.fit(X_train, y_train)
    prob = model.predict_proba(X_test)[:, 1]
    pred = model.predict(X_test)
    print(name,
          "| ROC-AUC", round(roc_auc_score(y_test, prob), 3),
          "| Avg precision", round(average_precision_score(y_test, prob), 3),
          "| Recall", round(recall_score(y_test, pred), 3),
          "| Precision", round(precision_score(y_test, pred), 3))
    fpr, tpr, _ = roc_curve(y_test, prob)
    plt.plot(fpr, tpr, label=name)
plt.plot([0, 1], [0, 1], "k--", label="Random guess")
plt.xlabel("False positive rate")
plt.ylabel("True positive rate")
plt.title("ROC curves on the test set")
plt.legend()
plt.tight_layout()
plt.savefig("images/roc_baseline.png", dpi=150)
