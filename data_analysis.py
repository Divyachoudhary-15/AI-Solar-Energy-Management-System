
import mysql.connector
import pandas as pd

# MySQL Database Connection
def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Divya@1503",
        database="solar_energy_db"
    )


# Fetch Solar Data
def analyze_solar_data():

    connection = get_connection()

    query = "SELECT * FROM solar_records"

    df = pd.read_sql(query, connection)

    connection.close()

    if df.empty:
        print("No solar data found!")
        return

    # Data Analysis
    total_generation = df["solar_generation"].sum()
    total_consumption = df["consumption"].sum()

    average_generation = df["solar_generation"].mean()
    average_consumption = df["consumption"].mean()

    highest_generation = df["solar_generation"].max()
    lowest_generation = df["solar_generation"].min()

    # Display Report
    print("\n===== SOLAR ENERGY ANALYSIS REPORT =====")

    print("Total Records:", len(df))

    print("Total Solar Generation:", round(total_generation, 2), "kWh")

    print("Total Electricity Consumption:", round(total_consumption, 2), "kWh")

    print("Average Daily Generation:", round(average_generation, 2), "kWh")

    print("Average Daily Consumption:", round(average_consumption, 2), "kWh")

    print("Highest Solar Generation:", highest_generation, "kWh")

    print("Lowest Solar Generation:", lowest_generation, "kWh")

    print("\n========================================")


# Run Program
if __name__ == "__main__":
    analyze_solar_data()
