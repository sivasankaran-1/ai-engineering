import numpy as np 

zeros = np.zeros((2,3))
ones = np.ones((2,3))


# Equally spaced numbers
values = np.linspace(0, 1, 5)

# Identity matrix
identity = np.eye(3)

print(zeros)
print(ones)
print(values)
print(identity)


#Indexing

import numpy as np

ages = np.array([22, 25, 30, 35, 40])

print(ages[0])   # First element
print(ages[2])   # Third element
print(ages[-1])  # Last element

#2d array
customers = np.array([
    [22, 50000],
    [25, 60000],
    [30, 75000]
])

print(customers[0, 0])
print(customers[1, 1])

#Slicing
ages = np.array([22, 25, 30, 35, 40, 45])

print(ages[1:4])
print(ages[:3])
print(ages[2:])
print(ages[::2])