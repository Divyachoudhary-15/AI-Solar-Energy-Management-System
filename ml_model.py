
import os
import mysql.connector
import pandas as pd

from sklearn.linear_model import LinearRegression
from sklearn.model_selection import KFold, cross_val_predict
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


# STEP 1: DATABASE CONNECTION

password = os.getenv("MYSQL_PASSWORD")

if not password:
    raise ValueError("MYSQL_PASSWORD environment variable not set.")

connection = mysql.connector.connect(
    host="localhost",
    user="root",
    password=password,
    database="solar_energy_db"
)

# STEP 2: LOAD DATA FROM MYSQL

try:
    query = """
    SELECT sunlight, temperature, solar_generation
    FROM solar_records
    ORDER BY id
    """

    df = pd.read_sql(query, connection)

finally:
    connection.close()


print("\n===== SOLAR ENERGY ML MODEL =====")

print("\nTotal Records:", len(df))

if len(df) < 5:
    raise ValueError("At least 5 records are required for 5-Fold evaluation.")

if df.isnull().values.any():
    raise ValueError("Dataset contains missing values.")

# STEP 3: SELECT FEATURES AND TARGET

X = df[["sunlight", "temperature"]]
y = df["solar_generation"]

# STEP 4: CREATE MODEL

model = LinearRegression()

# STEP 5: 5-FOLD CROSS VALIDATION

cv = KFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)

predictions = cross_val_predict(model, X, y, cv=cv)

# STEP 6: MODEL EVALUATION

mae = mean_absolute_error(y, predictions)
mse = mean_squared_error(y, predictions)
rmse = mse ** 0.5
r2 = r2_score(y, predictions)

print("\n===== MODEL EVALUATION =====")

print("MAE:", round(mae, 2))
print("MSE:", round(mse, 2))
print("RMSE:", round(rmse, 2))
print("R2 Score:", round(r2, 3))

# STEP 7: TRAIN FINAL MODEL ON ALL RECORDS

model.fit(X, y)

print("\nModel Training Completed Successfully!")

print("\n===== SOLAR ENERGY PREDICTION =====")

sunlight = float(input("Enter Sunlight Hours: "))
temperature = float(input("Enter Temperature in Celsius: "))

if sunlight < 0:
    raise ValueError("Sunlight hours cannot be negative.")

new_data = pd.DataFrame({
    "sunlight": [sunlight],
    "temperature": [temperature]
})

prediction = model.predict(new_data)

print(
    "\nPredicted Solar Energy:",
    round(float(prediction[0]), 2),
    "kWh"
)

print("\n===== MODEL COMPLETE =====")
