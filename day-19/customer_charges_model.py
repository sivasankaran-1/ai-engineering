
import numpy as np
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# Generate self-contained sample customer data
rng = np.random.default_rng(42)
n = 500

df = pd.DataFrame({
    "age": rng.integers(18, 75, n),
    "tenure": rng.integers(1, 73, n),
    "support_calls": rng.integers(0, 10, n),
    "plan": rng.choice(["Basic", "Standard", "Premium"], n)
})

plan_price = df["plan"].map({
    "Basic": 200,
    "Standard": 400,
    "Premium": 650
})

# Create a continuous target with some natural variation
df["monthly_charges"] = (
    plan_price
    + df["tenure"] * 1.5
    + df["age"] * 0.4
    + rng.normal(0, 35, n)
)

# Features and target
X = df[["age", "tenure", "support_calls", "plan"]]
y = df["monthly_charges"]

# Identify numeric and categorical columns
numeric_features = ["age", "tenure", "support_calls"]
categorical_features = ["plan"]

# Preprocessing pipelines
numeric_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="median")),
    ("scaler", StandardScaler())
])

categorical_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("encoder", OneHotEncoder(handle_unknown="ignore"))
])

preprocessor = ColumnTransformer([
    ("numeric", numeric_pipeline, numeric_features),
    ("categorical", categorical_pipeline, categorical_features)
])

# Full model pipeline
model = Pipeline([
    ("preprocessor", preprocessor),
    ("regressor", LinearRegression())
])

# Train/test split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# Train
model.fit(X_train, y_train)

# Evaluate
predictions = model.predict(X_test)

print("Customer Charges Model")
print("MAE:", round(mean_absolute_error(y_test, predictions), 2))
print("MSE:", round(mean_squared_error(y_test, predictions), 2))
print("R2:", round(r2_score(y_test, predictions), 3))

# Predict for a new customer
new_customer = pd.DataFrame([{
    "age": 32,
    "tenure": 24,
    "support_calls": 2,
    "plan": "Premium"
}])

result = model.predict(new_customer)[0]
print("Predicted monthly charges:", round(result, 2))

# Save the entire pipeline
joblib.dump(model, "customer_charges_model.pkl")
print("Customer charges model saved!")
