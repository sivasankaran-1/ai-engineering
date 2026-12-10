import numpy as np
from statistics import mode
import pandas as pd

charges = np.array([100, 200, 200, 400, 500])

print(np.mean(charges))

print(np.median(charges))

print(mode(charges))

A = np.array([48, 49, 50, 51, 52])
B = np.array([10, 30, 50, 70, 90])

print("A variance:", np.var(A))
print("B variance:", np.var(B))

print("A standard deviation:", np.std(A))
print("B standard deviation:", np.std(B))




np.random.seed(42)

results = np.random.choice(
    ["Heads", "Tails"],
    size=1000
)

heads = np.sum(results == "Heads")

print("Heads:", heads)
print("Probability:", heads / 1000)


data = {
    "experience": [1, 2, 3, 4, 5],
    "salary": [20000, 30000, 40000, 50000, 60000]
}

df = pd.DataFrame(data)

print(df.corr())