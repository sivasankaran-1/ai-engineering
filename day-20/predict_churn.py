
import joblib
import pandas as pd

# Load trained model
model = joblib.load("churn_model.pkl")

def predict_churn(
    tenure,
    support_calls,
    monthly_charges,
    threshold=0.7
):
    customer = pd.DataFrame([{
        "tenure": tenure,
        "support_calls": support_calls,
        "monthly_charges": monthly_charges
    }])
    print(customer)
    probability = model.predict_proba(customer)[0, 1]

    prediction = (
        "Churn" if probability >= threshold
        else "Not Churn"
    )

    return {
        "churn_probability": round(float(probability), 4),
        "prediction": prediction,
        "threshold": threshold
    }


result = predict_churn(
    tenure=3,
    support_calls=8,
    monthly_charges=1000
)

print(result)
