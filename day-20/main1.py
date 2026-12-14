
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import joblib

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report,
    roc_auc_score,
    log_loss,
    ConfusionMatrixDisplay
)

# 1. Generate sample customer dataset
rng = np.random.default_rng(42)
n = 1000

tenure = rng.integers(1, 73, n)
support_calls = rng.integers(0, 10, n)
monthly_charges = rng.integers(200, 1200, n)

# Create churn probabilities from customer behavior
logit = (
    1.2
    - 0.045 * tenure
    + 0.35 * support_calls
    + 0.001 * (monthly_charges - 700)
)

probabilities = 1 / (1 + np.exp(-logit))

churn = rng.binomial(1, probabilities)

df = pd.DataFrame({
    "tenure": tenure,
    "support_calls": support_calls,
    "monthly_charges": monthly_charges,
    "churn": churn
})

print("Dataset preview:")
print(df.head())

print("\nChurn distribution:")
print(df["churn"].value_counts())

# 2. Separate features and target
X = df[[
    "tenure",
    "support_calls",
    "monthly_charges"
]]

y = df["churn"]

# 3. Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# 4. Create pipeline
model = Pipeline([
    ("scaler", StandardScaler()),
    ("classifier", LogisticRegression(
        max_iter=1000,
        random_state=42
    ))
])

# 5. Train model
model.fit(X_train, y_train)

# 6. Predict classes and probabilities
predictions = model.predict(X_test)
prediction_probabilities = model.predict_proba(X_test)[:, 1]

# 7. Evaluate model
print("\nMODEL EVALUATION")

print("Accuracy:",
      round(accuracy_score(y_test, predictions), 3))

print("Precision:",
      round(precision_score(y_test, predictions), 3))

print("Recall:",
      round(recall_score(y_test, predictions), 3))

print("F1 Score:",
      round(f1_score(y_test, predictions), 3))

print("ROC-AUC:",
      round(roc_auc_score(y_test, prediction_probabilities), 3))

print("Log Loss:",
      round(log_loss(y_test, prediction_probabilities), 3))

print("\nClassification Report:")
print(classification_report(y_test, predictions))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, predictions))

# 8. Predict a new customer
new_customer = pd.DataFrame([{
    "tenure": 3,
    "support_calls": 8,
    "monthly_charges": 1000
}])

churn_probability = model.predict_proba(new_customer)[0, 1]

threshold = 0.5

prediction = (
    1 if churn_probability >= threshold else 0
)

print("\nNEW CUSTOMER PREDICTION")

print("Churn probability:",
      round(churn_probability, 3))

print("Prediction:",
      "Churn" if prediction == 1 else "Not Churn")

# 9. Save trained model
joblib.dump(model, "churn_model.pkl")

print("\nModel saved successfully!")

# 10. Display confusion matrix
ConfusionMatrixDisplay.from_predictions(
    y_test,
    predictions
)

plt.title("Customer Churn Confusion Matrix")
plt.savefig("confusion_matrix.png")
plt.show()
