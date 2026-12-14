
import numpy as np

# ----------------------------------------
# 1. Activation functions
# ----------------------------------------

def relu(x):
    return np.maximum(0, x)


def sigmoid(x):
    # Clipping prevents numerical overflow
    x = np.clip(x, -500, 500)
    return 1 / (1 + np.exp(-x))


# ----------------------------------------
# 2. Loss functions
# ----------------------------------------

def mse_loss(y_true, y_pred):
    return np.mean((y_true - y_pred) ** 2)


def binary_cross_entropy(y_true, y_pred):
    epsilon = 1e-7

    y_pred = np.clip(
        y_pred,
        epsilon,
        1 - epsilon
    )

    loss = -(
        y_true * np.log(y_pred)
        +
        (1 - y_true) * np.log(1 - y_pred)
    )

    return np.mean(loss)


# ----------------------------------------
# 3. Input data
# ----------------------------------------

# Two input features, one sample
X = np.array([
    [2.0, 3.0]
])

# Actual binary target
y_true = np.array([
    [1.0]
])


# ----------------------------------------
# 4. Initialize weights and biases
# ----------------------------------------

W1 = np.array([
    [0.5, 0.2, 0.3],
    [0.1, 0.4, 0.6]
])

b1 = np.array([
    [0.1, 0.2, 0.1]
])

W2 = np.array([
    [0.4],
    [0.7],
    [0.2]
])

b2 = np.array([
    [0.1]
])


# ----------------------------------------
# 5. Forward propagation
# ----------------------------------------

# Hidden layer weighted sum
Z1 = np.dot(X, W1) + b1

print("Hidden layer Z1:")
print(Z1)

# Hidden layer activation
A1 = relu(Z1)

print("\nHidden layer A1:")
print(A1)

# Output layer weighted sum
Z2 = np.dot(A1, W2) + b2

print("\nOutput layer Z2:")
print(Z2)

# Output layer activation
y_pred = sigmoid(Z2)

print("\nPredicted probability:")
print(y_pred)


# ----------------------------------------
# 6. Calculate loss
# ----------------------------------------

mse = mse_loss(y_true, y_pred)

bce = binary_cross_entropy(
    y_true,
    y_pred
)

print("\nMSE Loss:", round(mse, 6))

print("BCE Loss:", round(bce, 6))


# ----------------------------------------
# 7. Convert probability to prediction
# ----------------------------------------

predicted_class = (y_pred >= 0.5).astype(int)

print("\nPredicted class:")
print(predicted_class)

print("\nActual class:")
print(y_true.astype(int))
