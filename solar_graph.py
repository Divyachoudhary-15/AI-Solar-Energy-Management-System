
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split

# ---------------------------------
# LOAD DATASET
# ---------------------------------

df = pd.read_csv("solar_data.csv")

# ---------------------------------
# INPUT AND TARGET
# ---------------------------------

X = df[["Sunlight", "Temperature"]]
y = df["Solar_Generation"]

# ---------------------------------
# SPLIT DATA
# ---------------------------------

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42
)

# ---------------------------------
# TRAIN MODEL
# ---------------------------------

model = LinearRegression()

model.fit(X_train, y_train)

# ---------------------------------
# PREDICTION
# ---------------------------------

predictions = model.predict(X_test)

# ---------------------------------
# COMPARISON DATA
# ---------------------------------

comparison = pd.DataFrame({
    "Actual": y_test.values,
    "Predicted": predictions
})

comparison = comparison.reset_index(drop=True)

print("===== ACTUAL VS PREDICTED ENERGY =====")
print(comparison.round(2))

# ---------------------------------
# CREATE GRAPH
# ---------------------------------

plt.figure(figsize=(9, 5))

plt.plot(
    comparison.index + 1,
    comparison["Actual"],
    marker="o",
    label="Actual Solar Generation"
)

plt.plot(
    comparison.index + 1,
    comparison["Predicted"],
    marker="s",
    label="Predicted Solar Generation"
)

plt.title("Actual vs Predicted Solar Energy")

plt.xlabel("Testing Records")

plt.ylabel("Solar Energy (kWh)")

plt.legend()

plt.grid(True)

plt.tight_layout()

# ---------------------------------
# SAVE GRAPH
# ---------------------------------

plt.savefig("Actual_vs_Predicted.png")

plt.show()

print("\nGraph saved as Actual_vs_Predicted.png")
