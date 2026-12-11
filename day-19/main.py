
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)
import joblib

# 1. Create sample salary dataset
data = {
    "experience": [
        1, 2, 3, 4, 5, 6, 7, 8, 9, 10,
        2, 3, 5, 7, 8, 4, 6, 9, 10, 1
    ],
    "salary": [
        3, 5, 7, 9, 11, 13, 15, 17, 19, 21,
        4.5, 6.5, 10.5, 14.5, 16.5, 8.5, 12.5, 18.5, 20.5, 2.5
    ]
}

df = pd.DataFrame(data)

print("Dataset:")
print(df.head())

# 2. Separate input and output
X = df[["experience"]]
y = df["salary"]

# 3. Split training and testing data
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42
)

# 4. Create model
model = LinearRegression()

# 5. Train model
model.fit(X_train, y_train)

# 6. Predict on test data
predictions = model.predict(X_test)

# 7. Evaluate model
mae = mean_absolute_error(y_test, predictions)
mse = mean_squared_error(y_test, predictions)
rmse = np.sqrt(mse)
r2 = r2_score(y_test, predictions)

print("\nModel evaluation:")
print("MAE:", round(mae, 2))
print("MSE:", round(mse, 2))
print("RMSE:", round(rmse, 2))
print("R2 Score:", round(r2, 4))

# 8. Display learned parameters
print("\nModel parameters:")
print("Slope:", round(model.coef_[0], 2))
print("Intercept:", round(model.intercept_, 2))

# 9. Predict salary for a new employee
new_employee = pd.DataFrame({"experience": [6.5]})
predicted_salary = model.predict(new_employee)

print(
    "\nPredicted salary for 6.5 years:",
    round(predicted_salary[0], 2),
    "LPA"
)

# 10. Save trained model
joblib.dump(model, "salary_model.pkl")
print("\nModel saved successfully!")

# 11. Plot regression line
plt.scatter(
    X["experience"],
    y,
    label="Actual data"
)

sorted_data = X.sort_values("experience")
line_predictions = model.predict(sorted_data)

plt.plot(
    sorted_data["experience"],
    line_predictions,
    label="Regression line"
)

plt.xlabel("Years of Experience")
plt.ylabel("Salary (LPA)")
plt.title("Simple Linear Regression")
plt.legend()
plt.savefig("regression_plot.png")
plt.show()
