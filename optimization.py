
print("===== SOLAR ENERGY OPTIMIZATION SYSTEM =====")

# STEP 1: USER INPUT

generation = float(input("Enter Solar Energy Generated (kWh): "))
consumption = float(input("Enter Electricity Consumed (kWh): "))
battery_capacity = float(input("Enter Battery Capacity (kWh): "))


# STEP 2: INPUT VALIDATION

if generation < 0 or consumption < 0 or battery_capacity < 0:
    raise ValueError("Energy values cannot be negative.")


# STEP 3: ENERGY ANALYSIS

difference = generation - consumption

print("\n===== ENERGY ANALYSIS =====")
print("Solar Generation:", generation, "kWh")
print("Electricity Consumption:", consumption, "kWh")
print("Battery Capacity:", battery_capacity, "kWh")


# STEP 4: ENERGY OPTIMIZATION

if difference > 0:

    extra_energy = difference

    print("\nExtra Solar Energy:", extra_energy, "kWh")

    if battery_capacity > 0:

        stored_energy = min(extra_energy, battery_capacity)
        remaining_energy = extra_energy - stored_energy

        battery_percentage = (stored_energy / battery_capacity) * 100

        print("Estimated Energy Stored:", stored_energy, "kWh")
        print("Remaining Extra Energy:", remaining_energy, "kWh")
        print("Battery Utilization:", round(battery_percentage, 2), "%")

        print("\nSuggestion: Store surplus energy in battery.")

        if remaining_energy > 0:
            print("Suggestion: Use or export remaining surplus energy.")

    else:
        print("Battery is not available.")
        print("Suggestion: Consider installing a battery.")


elif difference < 0:

    shortage = abs(difference)

    print("\nEnergy Shortage:", shortage, "kWh")
    print("Suggestion: Reduce unnecessary electricity usage.")
    print("Additional electricity may be required.")


else:

    print("\nSolar Generation and Consumption are Balanced.")
    print("Suggestion: Continue efficient energy usage.")


print("\n===== OPTIMIZATION REPORT COMPLETED =====")
