import csv
import random
import datetime
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
import numpy as np
import os


LOG_FILE = "streetlight_logs.csv"
ERROR_LOG_FILE = "error_logs.csv"

def initialize_csv():
    if not os.path.exists(LOG_FILE):
        with open(LOG_FILE, mode='w', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(["Timestamp", "Streetlight_ID", "Time_of_Day", "Pedestrian_Count", "Peak_Hour", "Motion_Detected", "Ambient_Light", "Predicted_Brightness", "Actual_Brightness", "Energy_Consumption", "Fault_Status"])

    if not os.path.exists(ERROR_LOG_FILE):
        with open(ERROR_LOG_FILE, mode='w', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(["Timestamp", "Streetlight_ID", "Error_Type", "Description"])

def log_event(streetlight_id, time_of_day, pedestrian_count, peak_hour, motion, ambient_light, predicted_brightness, actual_brightness, energy_consumption, fault_status):
    with open(LOG_FILE, mode='a', newline='') as file:
        writer = csv.writer(file)
        writer.writerow([datetime.datetime.now(), streetlight_id, time_of_day, pedestrian_count, peak_hour, motion, ambient_light, predicted_brightness, actual_brightness, energy_consumption, fault_status])

    if fault_status == "Yes":
        log_error(streetlight_id, "Fault Detected", "Streetlight malfunction or failure detected.")

def log_error(streetlight_id, error_type, description):
    with open(ERROR_LOG_FILE, mode='a', newline='') as file:
        writer = csv.writer(file)
        writer.writerow([datetime.datetime.now(), streetlight_id, error_type, description])

def generate_sensor_data():
    motion = random.choice([0, 1])
    ambient_light = random.randint(0, 100)
    pedestrian_count = random.randint(0, 20)
    current_time = datetime.datetime.now()
    time_of_day = current_time.hour + current_time.minute / 60
    peak_hour = 1 if 18 <= current_time.hour <= 21 else 0
    return motion, ambient_light, pedestrian_count, time_of_day, peak_hour

def train_predictive_model_from_logs():
    if not os.path.exists(LOG_FILE):
        return train_default_model()

    try:
        df = pd.read_csv(LOG_FILE)
        df = df.dropna()
        X = df[["Ambient_Light", "Time_of_Day", "Pedestrian_Count", "Peak_Hour"]]
        y = df["Actual_Brightness"]

        model = RandomForestRegressor(n_estimators=100, random_state=42)
        model.fit(X, y)
        return model
    except Exception as e:
        log_error("SYSTEM", "Training Error", f"Failed to train from logs: {str(e)}")
        return train_default_model()

def train_default_model():
    data = {
        "Ambient_Light": np.random.randint(0, 101, 100),
        "Time_of_Day": np.random.uniform(0, 24, 100),
        "Pedestrian_Count": np.random.randint(0, 30, 100),
        "Peak_Hour": np.random.randint(0, 2, 100)
    }
    df = pd.DataFrame(data)
    df["Brightness"] = 100 - df["Ambient_Light"] + df["Pedestrian_Count"] * 1.2 + df["Peak_Hour"] * 10
    df["Brightness"] = df["Brightness"].clip(0, 100)

    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(df[["Ambient_Light", "Time_of_Day", "Pedestrian_Count", "Peak_Hour"]], df["Brightness"])
    return model

def adjust_brightness(motion, ambient_light, pedestrian_count, time_of_day, peak_hour, model, streetlight_id):
    try:
        input_data = [[ambient_light, time_of_day, pedestrian_count, peak_hour]]
        predicted_brightness = int(model.predict(input_data)[0])
    except Exception as e:
        log_error(streetlight_id, "Prediction Error", str(e))
        predicted_brightness = 50

    actual_brightness = min(100, predicted_brightness + 30) if motion else predicted_brightness
    energy_consumption = round((actual_brightness / 100) * 20, 2)
    fault_status = random.choice(["No", "Yes"] if random.random() < 0.05 else ["No"])

    return predicted_brightness, actual_brightness, energy_consumption, fault_status

initialize_csv()
model = train_predictive_model_from_logs()

for i in range(10):
    streetlight_id = f"SL_{i+1}"
    motion, ambient_light, pedestrian_count, time_of_day, peak_hour = generate_sensor_data()
    predicted_brightness, actual_brightness, energy_consumption, fault_status = adjust_brightness(
        motion, ambient_light, pedestrian_count, time_of_day, peak_hour, model, streetlight_id)
    log_event(streetlight_id, time_of_day, pedestrian_count, peak_hour, motion, ambient_light, predicted_brightness, actual_brightness, energy_consumption, fault_status)
    print(f"[{datetime.datetime.now()}] {streetlight_id}: Motion={motion}, Ambient={ambient_light}, Pedestrians={pedestrian_count}, Time={time_of_day:.2f}, Peak={peak_hour}, Brightness={actual_brightness}%, Energy={energy_consumption}W, Fault={fault_status}")