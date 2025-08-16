import json
import os

DATA_FILE = "user_data.json"

def load_data():
    if not os.path.exists(DATA_FILE):
        return {}
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

def add_xp(user_id, xp_to_add):
    data = load_data()
    user_id = str(user_id)
    if user_id not in data:
        data[user_id] = {"xp": 0, "level": 1}
    data[user_id]["xp"] += xp_to_add
    data[user_id]["level"] = calculate_level(data[user_id]["xp"])
    save_data(data)

def calculate_level(xp):
    level = 1
    threshold = 300
    while xp >= threshold:
        xp -= threshold
        threshold = int(threshold * 1.2)
        level += 1
    return level

def get_user_data(user_id):
    data = load_data()
    return data.get(str(user_id), {"xp": 0, "level": 1})
