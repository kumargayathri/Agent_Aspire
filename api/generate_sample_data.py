import random
import oracledb
from faker import Faker
from datetime import datetime, timedelta

fake = Faker()

# ✅ Oracle DB connection (edit these values)
conn = oracledb.connect(
    user="system",          # replace with your Oracle username
    password="123456",      # replace with your Oracle password
    dsn="localhost/xe"         # replace with your Oracle connection string
)

cursor = conn.cursor()

# Random helper functions
def random_gender():
    return random.choice(["Male", "Female", "Other"])

def random_race():
    return random.choice(["Caucasian","African","Asian","Hispanic","Middle Eastern","Native","Other"])

def random_weight_change_type():
    return random.choice(["increase", "decrease", "random"])

def random_bp_range():
    return random.choice(["normal","elevated","stage1","stage2","crisis"])

def random_hr_range():
    return random.choice(["normal","low","high"])

def random_steps_range():
    return random.choice(["sedentary","moderate","high"])

def random_spo2_range():
    return random.choice(["normal","slight-low","risk-low"])

# Generate 50 agents
for i in range(50):
    name = fake.first_name()
    description = fake.sentence()
    age = random.randint(20, 70)
    gender = random_gender()
    race = random_race()
    weight_from = random.uniform(55, 85)
    weight_to = weight_from + random.uniform(2, 10)
    weight_change_type = random_weight_change_type()
    weight_freq = random.randint(3, 10)
    weight_change_from = round(random.uniform(0.2, 0.8), 2)
    weight_change_to = round(random.uniform(0.9, 1.5), 2)
    hr_range = random_hr_range()
    bp_range = random_bp_range()
    steps_range = random_steps_range()
    spo2_range = random_spo2_range()
    sleep_deep_from = round(random.uniform(1.0, 2.0), 1)
    sleep_deep_to = round(sleep_deep_from + random.uniform(0.3, 0.8), 1)
    sleep_light_from = round(random.uniform(3.0, 4.0), 1)
    sleep_light_to = round(sleep_light_from + random.uniform(0.5, 1.0), 1)
    sleep_middle_from = round(random.uniform(1.0, 2.0), 1)
    sleep_middle_to = round(sleep_middle_from + random.uniform(0.5, 1.0), 1)
    hr_freq = random.randint(3, 6)
    bp_freq = random.randint(3, 6)
    sleep_freq = random.randint(3, 6)
    step_freq = random.randint(3, 6)
    spo2_freq = random.randint(3, 6)
    agent_duration = random.randint(10, 100)
    enabled = random.choice(["Y", "N"])

    cursor.execute("""
        INSERT INTO agents (
            name, description, age, gender, race, weight_from, weight_to,
            weight_change_type, weight_freq, weight_change_from, weight_change_to,
            hr_range, bp_range, steps_range, spo2_range,
            sleep_deep_from, sleep_deep_to, sleep_light_from, sleep_light_to,
            sleep_middle_from, sleep_middle_to, hr_freq, bp_freq, sleep_freq,
            step_freq, spo2_freq, agent_duration, enabled, created_at, updated_at
        ) VALUES (
            :1,:2,:3,:4,:5,:6,:7,
            :8,:9,:10,:11,
            :12,:13,:14,:15,
            :16,:17,:18,:19,
            :20,:21,:22,:23,:24,
            :25,:26,:27,:28,:29,:30
        )
    """, (
        name, description, age, gender, race, weight_from, weight_to,
        weight_change_type, weight_freq, weight_change_from, weight_change_to,
        hr_range, bp_range, steps_range, spo2_range,
        sleep_deep_from, sleep_deep_to, sleep_light_from, sleep_light_to,
        sleep_middle_from, sleep_middle_to, hr_freq, bp_freq, sleep_freq,
        step_freq, spo2_freq, agent_duration, enabled,
        datetime.now(), datetime.now()
    ))

conn.commit()
print("✅ Successfully inserted 50 random agents!")
cursor.close()
conn.close()
