print("================================")
print("     SOLAR ENERGY SYSTEM")
print("================================")

sunlight_hours = float(input("Enter sunlight hours: "))

solar_panel_capacity = float(input("Enter solar panel capacity (kW): "))

energy = sunlight_hours * solar_panel_capacity

print("Daily Solar Energy Generated:", energy, "kWh")

if energy >= 30:
    print("Solar Energy Status: Good")

elif energy >= 15:
    print("Solar Energy Status: Moderate")

else:
    print("Solar Energy Status: Low")
    
print("\n===== WEEKLY SOLAR ENERGY REPORT =====")

total_energy = 0

for day in range(1, 8):

    print("\nDay:", day)

    sunlight = float(input("Enter sunlight hours: "))

    daily_energy = sunlight * solar_panel_capacity

    total_energy = total_energy + daily_energy

    print("Daily Energy:", daily_energy, "kWh")

average_energy = total_energy / 7

print("\nTotal Weekly Energy:", total_energy, "kWh")

print("Average Daily Energy:", average_energy, "kWh")