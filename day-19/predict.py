import joblib
import pandas as pd

model = joblib.load("salary_model.pkl")

experience = 7

input_data = pd.DataFrame({
    "experience": [experience]
})

prediction = model.predict(input_data)

print(f"Experience: {experience} years")
print(f"Predicted salary: {prediction[0]:.2f} LPA")