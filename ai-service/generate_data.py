import pandas as pd
import numpy as np
from datetime import datetime, timedelta

np.random.seed(42)

rows = []

start_time = datetime.now() - timedelta(hours=10)

for i in range(500):

    timestamp = start_time + timedelta(minutes=i)

    temperature = np.random.normal(32, 4)
    humidity = np.random.normal(65, 8)
    methane = np.random.normal(1.2, 0.4)
    vibration = np.random.normal(4, 1)
    pressure = np.random.normal(100, 5)
    depth = np.random.normal(450, 30)
    production = np.random.normal(80, 10)

    equipment_status = "NORMAL"

    # Create abnormal readings
    if i % 57 == 0:
        temperature += 15
        methane += 2
        vibration += 5
        equipment_status = "WARNING"

    rows.append([
        timestamp,
        f"MINE-{(i % 3) + 1}",
        round(temperature, 2),
        round(humidity, 2),
        round(methane, 2),
        round(vibration, 2),
        round(pressure, 2),
        round(depth, 2),
        equipment_status,
        round(production, 2)
    ])


df = pd.DataFrame(rows, columns=[
    "timestamp",
    "mine_id",
    "temperature",
    "humidity",
    "methane_level",
    "vibration",
    "pressure",
    "depth",
    "equipment_status",
    "production_rate"
])

df.to_csv("data/mining_data.csv", index=False)

print("Mining dataset created successfully!")
print(f"Total records: {len(df)}")
print(df.head())