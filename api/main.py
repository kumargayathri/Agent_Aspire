from fastapi import FastAPI, APIRouter, HTTPException, Body, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel 
import cx_Oracle
import random
from datetime import datetime, timedelta
import jwt
from fastapi import Depends, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime, timedelta, date, time
import random

app = FastAPI()
router = APIRouter()
scheduler = BackgroundScheduler()

# Allow requests from React frontend (running on port 3000)
origins = [
    "http://localhost:3000"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
class LoginRequest(BaseModel):
    username: str
    password: str

def get_oracle_connection():
    try:
        dsn = cx_Oracle.makedsn("localhost", 1521, service_name="xe")  # change if needed
        conn = cx_Oracle.connect(user="system", password="123456", dsn=dsn)
        return conn
    except Exception as e:
        print("❌ Oracle connection error:", e)
        raise HTTPException(status_code=500, detail="Database connection failed")

SECRET_KEY = "santhiladatabot"  # Change this to a strong secret in production
ALGORITHM = "HS256"
security = HTTPBearer()

def create_access_token(data: dict):
    to_encode = data.copy()
    to_encode["exp"] = datetime.utcnow() + timedelta(hours=12)
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

# ✅ Dummy login route (later we can connect to Oracle DB)
# @app.post("/login")
# def login(data: LoginRequest):
#     if data.username == "admin" and data.password == "123":
#         return {"access_token": "fake-jwt-token", "token_type": "bearer"}
#     else:
#         raise HTTPException(status_code=401, detail="Invalid username or password")

@app.post("/login")
def login(data: LoginRequest):
    conn = get_oracle_connection()
    cursor = conn.cursor()
    query = """
        SELECT COUNT(*) FROM AGENT_USERS
        WHERE USERNAME = :username AND PASSWORD = :password
    """
    cursor.execute(query, username=data.username, password=data.password)
    result = cursor.fetchone()
    cursor.close()
    conn.close()
    if result and result[0] > 0:
        access_token = create_access_token({"sub": data.username})
        return {"access_token": access_token, "token_type": "bearer"}
    else:
        raise HTTPException(status_code=401, detail="Invalid username or password")

# Example: protect an endpoint
@app.get("/agents")
def get_agents(user=Depends(verify_token)):
    conn = get_oracle_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM agents ORDER BY id")
    columns = [col[0].lower() for col in cur.description]
    agents = [
        dict(zip(columns, row))
        for row in cur.fetchall()
    ]
    cur.close()
    conn.close()
    return {"agents": agents}

# @app.get("/dashboard")
# def dashboard():
#     return {"message": "Hi FastAPI 👋"}

class Agent(BaseModel):
    name: str
    age: int
    gender: str
    race: str
    weight_from: float
    weight_to: float
    weight_change_type: str
    weight_freq: int
    hr_range_id: int
    heart_rate_label: str
    bp_range_id: int
    bp_label: str
    step_range_id: int
    step_label: str
    spo2_range_id: int
    spo2_label: str
    sleep_deep_from: float
    sleep_deep_to: float
    sleep_light_from: float
    sleep_light_to: float
    sleep_middle_from: float
    sleep_middle_to: float
    hr_freq: int
    bp_freq: int
    sleep_freq: int
    step_freq: int
    spo2_freq: int
    agent_duration: int

@app.post("/agents/create")
def create_agent(agent: Agent):
    try:
        conn = get_oracle_connection()
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO agents (
                name, age, gender, race,
                weight, weight_change_type, weight_freq,weight_changed_from,weight_changed_to,
                hr_range_id, heart_rate_label,
                bp_range_id, bp_label,
                step_range_id, step_label,
                spo2_range_id, spo2_label,
                sleep_deep_from, sleep_deep_to, sleep_light_from, sleep_light_to,
                sleep_middle_from, sleep_middle_to,
                hr_freq, bp_freq, sleep_freq, step_freq, spo2_freq,
                agent_duration
            ) VALUES (
                :name, :age, :gender, :race,
                :weight,:weight_change_type, :weight_freq,:weight_changed_from,:weight_changed_to,
                :hr_range_id, :heart_rate_label,
                :bp_range_id, :bp_label,
                :step_range_id, :step_label,
                :spo2_range_id, :spo2_label,
                :sleep_deep_from, :sleep_deep_to, :sleep_light_from, :sleep_light_to,
                :sleep_middle_from, :sleep_middle_to,
                :hr_freq, :bp_freq, :sleep_freq, :step_freq, :spo2_freq,
                :agent_duration
            )
        """, agent.dict())

        conn.commit()
        cur.close()
        conn.close()
        return {"message": "✅ Agent saved successfully!"}
    except Exception as e:
        print("❌ Error inserting agent:", e)
        raise HTTPException(status_code=500, detail=str(e))


# # main.py
# from fastapi import FastAPI, Depends, HTTPException
# from fastapi.middleware.cors import CORSMiddleware
# from sqlalchemy.orm import Session
# from database import SessionLocal, engine, Base
# import models, schemas

# # Create tables (only first time)
# Base.metadata.create_all(bind=engine)

# app = FastAPI()

# # Allow React frontend
# origins = ["http://localhost:3000","http://127.0.0.1:3000"]

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=origins,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# # Dependency to get DB session
# def get_db():
#     db = SessionLocal()
#     try:
#         yield db
#     finally:
#         db.close()


# # -----------------------------
# # Login Route
# # -----------------------------
# @app.post("/login")
# def login(data: schemas.LoginRequest, db: Session = Depends(get_db)):
#     user = (
#         db.query(models.AgentUser)
#         .filter(models.AgentUser.username == data.username)
#         .filter(models.AgentUser.password == data.password)
#         .first()
#     )

#     if not user:
#         raise HTTPException(status_code=401, detail="Invalid username or password")

#     return {"access_token": "oracle-jwt-token", "token_type": "bearer"}


# # -----------------------------
# # Create Agent Route
# # -----------------------------
# @app.post("/agents/create")
# def create_agent(agent: schemas.AgentCreate, db: Session = Depends(get_db)):
#     db_agent = models.Agent(**agent.dict())
#     db.add(db_agent)
#     db.commit()
#     db.refresh(db_agent)
#     return {"message": "✅ Agent created successfully!", "agent_id": db_agent.id}


# # -----------------------------
# # Dashboard Route
# # -----------------------------
# @app.get("/dashboard")
# def dashboard():
#     return {"message": "Welcome to Agent Dashboard!"}

@app.get("/heart-rate-range/{age}")
def get_heart_rate_range(age: int):
    try:
        conn = get_oracle_connection()
        cursor = conn.cursor()

        query = """
            SELECT id, age_min, age_max, normal_range_min, normal_range_max,
                low_rhr_min, low_rhr_max, high_rhr
            FROM AGENT_HEART_RATE_RANGES
            WHERE :age BETWEEN age_min AND age_max
        """
        cursor.execute(query, age=age)  # <-- bind age variable
        result = cursor.fetchone()

        cursor.close()
        conn.close()

        if not result:
            raise HTTPException(status_code=404, detail="No heart rate range found for this age")

        return {
            "id": result[0],
            "age_min": result[1],
            "age_max": result[2],
            "normal_range_min": result[3],
            "normal_range_max": result[4],
            "low_rhr_min": result[5],
            "low_rhr_max": result[6],
            "high_rhr": result[7],
        }

    except HTTPException:
        raise
    except Exception as e:
        print("❌ Error fetching heart rate range:", e)
        raise HTTPException(status_code=500, detail="Error fetching heart rate range")

@app.get("/bp-range/{age}")
def get_bp_range(age: int):
    conn = get_oracle_connection()
    cursor = conn.cursor()
    query = """
        SELECT id, normal_sys_max, normal_dia_max, elevated_sys_max, elevated_dia_max, stage1_sys_max, stage1_dia_max, stage2_sys_max, stage2_dia_max, crisis_sys_max, crisis_dia_max
        FROM AGENT_BP_RANGES
        WHERE :age BETWEEN age_min AND age_max
    """
    cursor.execute(query, age=age)  # <-- bind age variable
    result = cursor.fetchone()
    cursor.close()
    conn.close()
    if not result:
        raise HTTPException(status_code=404, detail="No BP range found for this age")
    return {
        "id": result[0],
        "normal_sys_max": result[1],
        "normal_dia_max": result[2],
        "elevated_sys_max": result[3],
        "elevated_dia_max": result[4],
        "stage1_sys_max": result[5],
        "stage1_dia_max": result[6],
        "stage2_sys_max": result[7],
        "stage2_dia_max": result[8],
        "crisis_sys_max": result[9],
        "crisis_dia_max": result[10],
    }

@app.get("/step-range/{age}")
def get_step_range(age: int):
    conn = get_oracle_connection()
    cursor = conn.cursor()
    query = """
        SELECT ROW_NUMBER() OVER (ORDER BY age_min) AS id, sedentary_min, sedentary_max, moderately_active_min, moderately_active_max, highly_active
        FROM AGENT_STEP_RANGES
        WHERE :age BETWEEN age_min AND age_max
    """
    cursor.execute(query, age=age)
    result = cursor.fetchone()
    cursor.close()
    conn.close()
    if not result:
        raise HTTPException(status_code=404, detail="No step range found for this age")
    return {
        "id": result[0],
        "sedentary_min": result[1],
        "sedentary_max": result[2],
        "active_min": result[3],
        "active_max": result[4],
        "highly_active": result[5],
    }

@app.get("/spo2-range")
def get_spo2_range():
    conn = get_oracle_connection()
    cursor = conn.cursor()
    query = """
        SELECT ROW_NUMBER() OVER (ORDER BY status) AS id, status, spo2_min, spo2_max, typical_min, typical_max
        FROM AGENT_SPO2_RANGES
    """
    cursor.execute(query)
    results = cursor.fetchall()
    cursor.close()
    conn.close()
    if not results:
        raise HTTPException(status_code=404, detail="No SpO2 range found")
    return [
        {
            "id": row[0],
            "status": row[1],
            "spo2_min": row[2],
            "spo2_max": row[3],
            "typical_min": row[4],
            "typical_max": row[5],
        }
        for row in results
    ]

# When fetching agent details, use both the *_id and *_label to fetch the correct min/max from the related table.
# For example, for heart rate:
@app.get("/agents/{agent_id}")
def get_agent(agent_id: int):
    conn = get_oracle_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM agents WHERE id = :id", id=agent_id)
    row = cur.fetchone()
    columns = [col[0].lower() for col in cur.description]
    cur.close()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Agent not found")
    return dict(zip(columns, row))

# 1. Get all agents (for sidebar and agent list)
# @app.get("/agents")
# def get_agents():
#     conn = get_oracle_connection()
#     cur = conn.cursor()
#     # Fetch all columns for full agent info
#     cur.execute("SELECT * FROM agents ORDER BY id")
#     columns = [col[0].lower() for col in cur.description]
#     agents = [
#         dict(zip(columns, row))
#         for row in cur.fetchall()
#     ]
#     cur.close()
#     conn.close()
#     return {"agents": agents}

# 2. Delete agent
@app.delete("/agents/{agent_id}")
def delete_agent(agent_id: int):
    conn = get_oracle_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM agents WHERE id = :id", id=agent_id)
    conn.commit()
    cur.close()
    conn.close()
    return {"message": "Agent deleted"}

# 3. Update agent


@app.put("/agents/{agent_id}/update")
def update_agent(agent_id: int, agent: dict = Body(...)):
    conn = get_oracle_connection()
    cur = conn.cursor()
    try:
        # Ensure there's data to update
        if not agent:
            raise HTTPException(status_code=400, detail="No data provided for update")

        # Validate columns that exist in the table to avoid ORA-00904
        valid_columns = [
            "name", "age", "gender", "race", "weight", "weight_freq","weight_change_type","weight_changed_from","weight_changed_to",
            "hr_range_id", "bp_range_id", "step_range_id", "spo2_range_id",
            "heart_rate_label", "bp_label", "step_label", "spo2_label",
            "sleep_deep_from", "sleep_deep_to", "sleep_light_from", "sleep_light_to",
            "sleep_middle_from", "sleep_middle_to", "hr_freq", "bp_freq",
            "sleep_freq", "step_freq", "spo2_freq"
        ]
        update_data = {k: v for k, v in agent.items() if k in valid_columns}

        if not update_data:
            raise HTTPException(status_code=400, detail="No valid fields to update")

        # Build dynamic SET clause
        set_clause = ", ".join([f"{k} = :{k}" for k in update_data.keys()])
        update_data["id"] = agent_id

        query = f"UPDATE agents SET {set_clause} WHERE id = :id"
        cur.execute(query, update_data)
        conn.commit()

        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Agent not found")

        return {"message": "✅ Agent updated successfully"}
    
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    
    finally:
        cur.close()
        conn.close()


# 4. Get unique agent names (for sidebar, optional)
@app.get("/agents/names")
def get_agent_names():
    conn = get_oracle_connection()
    cur = conn.cursor()
    cur.execute("SELECT DISTINCT name FROM agents ORDER BY name")
    names = [row[0] for row in cur.fetchall()]
    cur.close()
    conn.close()
    return {"names": names}

# 5. Get emulated data for an agent (stub)
@app.get("/agents/{agent_id}/emulated")
def get_agent_emulated(agent_id: int):
    # TODO: Replace with real emulated data when table is created
    # For now, just return a stub
    return {
        "agent_id": agent_id,
        "emulated_data": [
            {"timestamp": "2024-06-01T10:00:00", "heart_rate": 75, "bp": "120/80"},
            {"timestamp": "2024-06-01T11:00:00", "heart_rate": 78, "bp": "122/82"},
        ]
    }

# --- Heart Rate Range CRUD ---
@app.get("/settings/heart-rate")
def list_heart_rate_ranges():
    conn = get_oracle_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM AGENT_HEART_RATE_RANGES ORDER BY id")
    columns = [col[0].lower() for col in cur.description]
    data = [dict(zip(columns, row)) for row in cur.fetchall()]
    cur.close()
    conn.close()
    return data

@app.post("/settings/heart-rate")
def create_heart_rate_range(item: dict = Body(...)):
    conn = get_oracle_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO AGENT_HEART_RATE_RANGES
        (age_min, age_max, normal_range_min, normal_range_max, low_rhr_min, low_rhr_max, high_rhr)
        VALUES (:age_min, :age_max, :normal_range_min, :normal_range_max, :low_rhr_min, :low_rhr_max, :high_rhr)
    """, item)
    conn.commit()
    cur.close()
    conn.close()
    return {"message": "Created"}

@app.put("/settings/heart-rate/{id}")
def update_heart_rate_range(id: int, item: dict = Body(...)):
    conn = get_oracle_connection()
    cur = conn.cursor()
    set_clause = ", ".join([f"{k} = :{k}" for k in item.keys()])
    item["id"] = id
    cur.execute(f"UPDATE AGENT_HEART_RATE_RANGES SET {set_clause} WHERE id = :id", item)
    conn.commit()
    cur.close()
    conn.close()
    return {"message": "Updated"}

@app.delete("/settings/heart-rate/{id}")
def delete_heart_rate_range(id: int):
    conn = get_oracle_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM AGENT_HEART_RATE_RANGES WHERE id = :id", id=id)
    conn.commit()
    cur.close()
    conn.close()
    return {"message": "Deleted"}

# --- BP Range CRUD ---
@app.get("/settings/bp")
def list_bp_ranges():
    conn = get_oracle_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM AGENT_BP_RANGES ORDER BY id")
    columns = [col[0].lower() for col in cur.description]
    data = [dict(zip(columns, row)) for row in cur.fetchall()]
    cur.close()
    conn.close()
    return data

@app.post("/settings/bp")
def create_bp_range(item: dict = Body(...)):
    conn = get_oracle_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO AGENT_BP_RANGES
        (age_min, age_max, normal_min, normal_max, elevated_min, elevated_max, stage1_min, stage1_max, stage2_min, stage2_max, crisis_min, crisis_max)
        VALUES (:age_min, :age_max, :normal_min, :normal_max, :elevated_min, :elevated_max, :stage1_min, :stage1_max, :stage2_min, :stage2_max, :crisis_min, :crisis_max)
    """, item)
    conn.commit()
    cur.close()
    conn.close()
    return {"message": "Created"}

@app.put("/settings/bp/{id}")
def update_bp_range(id: int, item: dict = Body(...)):
    # Remove 'id' from item if present, as it is an identity column and cannot be updated
    item = {k: v for k, v in item.items() if k != "id"}
    set_clause = ", ".join([f"{k} = :{k}" for k in item.keys()])
    item["id"] = id
    conn = get_oracle_connection()
    cur = conn.cursor()
    cur.execute(f"UPDATE AGENT_BP_RANGES SET {set_clause} WHERE id = :id", item)
    conn.commit()
    cur.close()
    conn.close()
    return {"message": "Updated"}

@app.delete("/settings/bp/{id}")
def delete_bp_range(id: int):
    conn = get_oracle_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM AGENT_BP_RANGES WHERE id = :id", id=id)
    conn.commit()
    cur.close()
    conn.close()
    return {"message": "Deleted"}

# --- SpO2 Range CRUD ---
@app.get("/settings/spo2")
def list_spo2_ranges():
    conn = get_oracle_connection()
    cur = conn.cursor()
    # Fix: Explicitly select columns and ROWID for Oracle
    cur.execute("SELECT id, status, spo2_min, spo2_max, typical_min, typical_max FROM AGENT_SPO2_RANGES ORDER BY status")
    columns = [col[0].lower() for col in cur.description]
    data = [dict(zip(columns, row)) for row in cur.fetchall()]
    cur.close()
    conn.close()
    return data

@app.post("/settings/spo2")
def create_spo2_range(item: dict = Body(...)):
    conn = get_oracle_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO AGENT_SPO2_RANGES
        (status, spo2_min, spo2_max, typical_min, typical_max)
        VALUES (:status, :spo2_min, :spo2_max, :typical_min, :typical_max)
    """, item)
    conn.commit()
    cur.close()
    conn.close()
    return {"message": "Created"}

@app.put("/settings/spo2/{rowid}")
def update_spo2_range(rowid: str, item: dict = Body(...)):
    # Remove 'id' from item if present, as it is an identity column and cannot be updated
    item = {k: v for k, v in item.items() if k != "id"}
    set_clause = ", ".join([f"{k} = :{k}" for k in item.keys()])
    conn = get_oracle_connection()
    cur = conn.cursor()
    cur.execute(f"UPDATE AGENT_SPO2_RANGES SET {set_clause} WHERE id = '{rowid}'", item)
    conn.commit()
    cur.close()
    conn.close()
    return {"message": "Updated"}

@app.delete("/settings/spo2/{rowid}")
def delete_spo2_range(rowid: str):
    conn = get_oracle_connection()
    cur = conn.cursor()
    cur.execute(f"DELETE FROM AGENT_SPO2_RANGES WHERE ROWID = '{rowid}'")
    conn.commit()
    cur.close()
    conn.close()
    return {"message": "Deleted"}

# --- Steps Range CRUD ---
@app.get("/settings/steps")
def list_step_ranges():
    conn = get_oracle_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, age_min, age_max, sedentary_min, sedentary_max, moderately_active_min, moderately_active_max, highly_active FROM AGENT_STEP_RANGES ORDER BY age_min")
    columns = [col[0].lower() for col in cur.description]
    data = [dict(zip(columns, row)) for row in cur.fetchall()]
    cur.close()
    conn.close()
    return data

@app.post("/settings/steps")
def create_step_range(item: dict = Body(...)):
    conn = get_oracle_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO AGENT_STEP_RANGES
        (age_min, age_max, sedentary_min, sedentary_max, moderately_active_min, moderately_active_max, highly_active)
        VALUES (:age_min, :age_max, :sedentary_min, :sedentary_max, :moderately_active_min, :moderately_active_max, :highly_active)
    """, item)
    conn.commit()
    cur.close()
    conn.close()
    return {"message": "Created"}

@app.put("/settings/steps/{rowid}")
def update_step_range(rowid: str, item: dict = Body(...)):
    item = {k: v for k, v in item.items() if k != "id"}
    set_clause = ", ".join([f"{k} = :{k}" for k in item.keys()])
    conn = get_oracle_connection()
    cur = conn.cursor()
    cur.execute(f"UPDATE AGENT_STEP_RANGES SET {set_clause} WHERE id = '{rowid}'", item)
    conn.commit()
    cur.close()
    conn.close()
    return {"message": "Updated"}

@app.delete("/settings/steps/{rowid}")
def delete_step_range(rowid: str):
    conn = get_oracle_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM AGENT_STEP_RANGES WHERE rowid = :rowid", rowid=rowid)
    conn.commit()
    cur.close()
    conn.close()
    return {"message": "Deleted"}

# Update get_range_value to accept agent_age as an optional positional argument
def get_range_value(table, range_id, label, agent_age=None):
    conn = get_oracle_connection()
    cur = conn.cursor()
    if table == "AGENT_HEART_RATE_RANGES":
        cur.execute("SELECT normal_range_min, normal_range_max, low_rhr_min, low_rhr_max, high_rhr FROM AGENT_HEART_RATE_RANGES WHERE id = :id", id=range_id)
        row = cur.fetchone()
        if label == "Normal":
            min_val, max_val = row[0], row[1]
        elif label == "Low":
            min_val, max_val = row[2], row[3]
        elif label == "High":
            min_val, max_val = row[4], row[4]
        else:
            min_val, max_val = row[0], row[1]
    elif table == "AGENT_BP_RANGES":
        cur.execute("SELECT normal_min, normal_max, elevated_min, elevated_max, stage1_min, stage1_max, stage2_min, stage2_max, crisis_min, crisis_max FROM AGENT_BP_RANGES WHERE id = :id", id=range_id)
        row = cur.fetchone()
        if label == "Normal":
            min_val, max_val = row[0], row[1]
        elif label == "Elevated":
            min_val, max_val = row[2], row[3]
        elif label == "Stage 1":
            min_val, max_val = row[4], row[5]
        elif label == "Stage 2":
            min_val, max_val = row[6], row[7]
        elif label == "Crisis":
            min_val, max_val = row[8], row[9]
        else:
            min_val, max_val = row[0], row[1]
    elif table == "AGENT_STEP_RANGES":
        cur.execute("SELECT sedentary_min, sedentary_max, moderately_active_min, moderately_active_max, highly_active FROM AGENT_STEP_RANGES WHERE id = :id", id=range_id)
        row = cur.fetchone()
        if label == "Sedentary":
            min_val, max_val = row[0], row[1]
        elif label == "Active":
            min_val, max_val = row[2], row[3]
        elif label == "Highly Active":
            min_val, max_val = row[4], row[4]
        else:
            min_val, max_val = row[0], row[1]
    elif table == "AGENT_SPO2_RANGES":
        cur.execute("SELECT spo2_min, spo2_max FROM AGENT_SPO2_RANGES WHERE id = :id", id=range_id)
        row = cur.fetchone()
        min_val, max_val = row[0], row[1]
    else:
        min_val, max_val = 0, 0
    cur.close()
    conn.close()
    return min_val, max_val

def random_sleep_state():
    return random.choice(['Light', 'Deep', 'Middle'])

def random_bool():
    return random.choice([0, 1])

@app.post("/agents/generate-data")
def generate_data_for_all_agents():
    conn = get_oracle_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM agents WHERE status = 'active'")
    columns = [col[0].lower() for col in cur.description]
    agents = [dict(zip(columns, row)) for row in cur.fetchall()]
    cur.close()
    conn.close()

    now = datetime.now()
    for agent in agents:
        duration_days = agent.get('agent_duration', 1)
        for day in range(duration_days):
            base_time = now - timedelta(days=duration_days - day)
            # HR
            hr_min, hr_max = get_range_value("AGENT_HEART_RATE_RANGES", agent['hr_range_id'], agent['heart_rate_label'])
            # BP
            bp_min, bp_max = get_range_value("AGENT_BP_RANGES", agent['bp_range_id'], agent['bp_label'])
            if bp_min > bp_max:
                bp_min, bp_max = bp_max, bp_min
            # Steps: pass agent['age'] as the fourth argument (positional, not keyword)
            steps_min, steps_max = get_range_value("AGENT_STEP_RANGES", agent['step_range_id'], agent['step_label'], agent['age'])
            # SpO2
            spo2_min, spo2_max = get_range_value("AGENT_SPO2_RANGES", agent['spo2_range_id'], agent['spo2_label'])

            for i in range(agent.get('hr_freq', 1)):
                t = base_time + timedelta(minutes=24*60/agent.get('hr_freq', 1)*i)
                heart_rate = random.randint(hr_min, hr_max)
                systolic = random.randint(bp_min, bp_max)
                diastolic = random.randint(60, 90)
                spo2 = round(random.uniform(spo2_min, spo2_max), 1)
                steps = random.randint(steps_min, steps_max)
                sleep_deep = round(random.uniform(agent.get('sleep_deep_from', 1), agent.get('sleep_deep_to', 2)), 1)
                sleep_light = round(random.uniform(agent.get('sleep_light_from', 1), agent.get('sleep_light_to', 2)), 1)
                sleep_middle = round(random.uniform(agent.get('sleep_middle_from', 1), agent.get('sleep_middle_to', 2)), 1)
                sleep_total = round(sleep_deep + sleep_light + sleep_middle, 1)
                current_weight = round(random.uniform(agent.get('weight_from', 50), agent.get('weight_to', 70)), 2)
                sleep_state = random_sleep_state()
                alert_flag = random_bool()
                recorded_at = t

                # Insert into Agent_Generated_Data
                conn2 = get_oracle_connection()
                cur2 = conn2.cursor()
                cur2.execute("""
                    INSERT INTO Agent_Generated_Data (
                        agent_id, heart_rate, systolic, diastolic, spo2, steps,
                        sleep_deep, sleep_light, sleep_middle, sleep_total,
                        current_weight, sleep_state, alert_flag, recorded_at
                    ) VALUES (
                        :agent_id, :heart_rate, :systolic, :diastolic, :spo2, :steps,
                        :sleep_deep, :sleep_light, :sleep_middle, :sleep_total,
                        :current_weight, :sleep_state, :alert_flag, :recorded_at
                    )
                """, {
                    "agent_id": agent['id'],
                    "heart_rate": heart_rate,
                    "systolic": systolic,
                    "diastolic": diastolic,
                    "spo2": spo2,
                    "steps": steps,
                    "sleep_deep": sleep_deep,
                    "sleep_light": sleep_light,
                    "sleep_middle": sleep_middle,
                    "sleep_total": sleep_total,
                    "current_weight": current_weight,
                    "sleep_state": sleep_state,
                    "alert_flag": alert_flag,
                    "recorded_at": recorded_at
                })
                conn2.commit()
                cur2.close()
                conn2.close()
    return {"message": "Data generated for all active agents."}

@app.get("/agents/{agent_id}/generated-data")
def get_generated_data(agent_id: int):
    conn = get_oracle_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT id, agent_id, heart_rate, systolic, diastolic, spo2, steps,
               sleep_deep, sleep_light, sleep_middle, sleep_total,
               current_weight, sleep_state, alert_flag, recorded_at
        FROM Agent_Generated_Data
        WHERE agent_id = :agent_id
        ORDER BY recorded_at DESC
    """, agent_id=agent_id)
    columns = [col[0].lower() for col in cur.description]
    data = [dict(zip(columns, row)) for row in cur.fetchall()]
    cur.close()
    conn.close()
    return data


# @app.post("/agents/generate-data")
# def generate_data_for_all_agents():
#     conn = get_oracle_connection()
#     cur = conn.cursor()
#     cur.execute("SELECT * FROM agents WHERE status = 'active'")
#     columns = [col[0].lower() for col in cur.description]
#     agents = [dict(zip(columns, row)) for row in cur.fetchall()]
#     cur.close()
#     conn.close()

#     now = datetime.now()
#     for agent in agents:
#         # Get agent's created_at and AGENT_DURATION
#         created_at = agent.get('created_at')
#         if not created_at:
#             created_at = now
#         duration_days = agent.get('agent_duration', 1)
#         days_active = (now.date() - created_at.date()).days
#         if days_active >= duration_days:
#             # Set agent to inactive
#             conn2 = get_oracle_connection()
#             cur2 = conn2.cursor()
#             cur2.execute("UPDATE agents SET status = 'inactive' WHERE id = :id", id=agent['id'])
#             conn2.commit()
#             cur2.close()
#             conn2.close()
#             continue

#         # For each metric, generate data at the correct intervals
#         metrics = [
#             ("hr_freq", "heart_rate"),
#             ("bp_freq", "bp"),
#             ("step_freq", "steps"),
#             ("sleep_freq", "sleep"),
#             ("spo2_freq", "spo2"),
#         ]
#         for metric_freq, metric_name in metrics:
#             freq = agent.get(metric_freq, 0)
#             if not freq or freq <= 0:
#                 continue
#             interval_minutes = 24 * 60 // freq
#             for i in range(freq):
#                 record_time = now.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(minutes=i * interval_minutes)
#                 # Generate random values for each metric as before
#                 # Example for HR:
#                 if metric_name == "heart_rate":
#                     hr_min, hr_max = get_range_value("AGENT_HEART_RATE_RANGES", agent['hr_range_id'], agent['heart_rate_label'])
#                     heart_rate = random.randint(hr_min, hr_max)
#                     # Insert into Agent_Generated_Data with the correct record_time
#                     cur3 = conn.cursor()
#                     cur3.execute("""
#                         INSERT INTO Agent_Generated_Data (
#                             agent_id, heart_rate, recorded_at
#                         ) VALUES (
#                             :agent_id, :heart_rate, :recorded_at
#                         )
#                     """, {
#                         "agent_id": agent["id"],
#                         "heart_rate": heart_rate,
#                         "recorded_at": record_time
#                     })
#                     conn.commit()
#                     cur3.close()
#                 # Repeat for other metrics...
#     return {"message": "Data generated for all active agents."}

    
@app.put("/agents/{agent_id}/status")
def toggle_status(agent_id: int):
    conn = get_oracle_connection()
    cur = conn.cursor()
    try:
        cur.execute("SELECT status FROM agents WHERE id = :id", {"id": agent_id})
        row = cur.fetchone()
        if not row:
            return {"error": f"Agent with ID {agent_id} not found"}
        current_status = row[0].lower() if row[0] else "inactive"
        new_status = "inactive" if current_status == "active" else "active"
        cur.execute(
            "UPDATE agents SET status = :status WHERE id = :id",
            {"status": new_status, "id": agent_id}
        )
        conn.commit()
        return {"message": f"Agent status updated to {new_status}", "status": new_status}
        
    except Exception as e:
        conn.rollback()
        return {"error": str(e)}

    finally:
        cur.close()
        conn.close()

# -------------------------------
# Generate random HR data for one agent
# -------------------------------
def generate_hr_for_agent(agent_id: int, freq: int, min_hr: int, max_hr: int):
    """
    Divide 24 hours into `freq` intervals and insert random HR values.
    """
    conn = None
    cur = None
    try:
        conn = get_oracle_connection()
        cur = conn.cursor()

        now = datetime.now()
        base_time = datetime.combine(date.today(), time(0, 0, 0))  # today midnight
        interval = 24 / freq  # divide 24 hours evenly
        data_to_insert = []

        for i in range(freq):
            hr_value = random.randint(min_hr, max_hr)
            data_to_insert.append((agent_id,hr_value,now))

        cur.executemany("""
            INSERT INTO AGENT_HR_RANDOM_DATA (agent_id, heart_rate_value, created_at)
            VALUES (:1, :2, :3)
        """, data_to_insert)
        conn.commit()

        print(f"✅ Generated {freq} HR values for agent {agent_id}")
    except Exception as e:
        print("❌ Error generating HR:", e)
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()

def generate_bp_for_agent(agent_id: int, freq: int, sys_min: int, sys_max: int, dia_min: int, dia_max: int):
    """
    Divide 24 hours into `freq` intervals and insert random BP values.
    """
    conn = None
    cur = None
    try:
        conn = get_oracle_connection()
        cur = conn.cursor()

        now = datetime.now()
        base_time = datetime.combine(date.today(), time(0, 0, 0))
        interval = 24 / freq
        data_to_insert = []

        for i in range(freq):
            sys_value = random.randint(sys_min, sys_max)
            dia_value = random.randint(dia_min, dia_max)
            data_to_insert.append((agent_id, sys_value, dia_value, now))

        cur.executemany("""
            INSERT INTO AGENT_BP_RANDOM_DATA (agent_id, systolic_value, diastolic_value, created_at)
            VALUES (:1, :2, :3, :4)
        """, data_to_insert)
        conn.commit()

        print(f"✅ Generated {freq} BP values for agent {agent_id}")
    except Exception as e:
        print("❌ Error generating BP:", e)
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()

def generate_steps_for_agent(agent_id: int, freq: int, min_steps: int, max_steps: int):
    """
    Divide 24 hours into `freq` intervals and insert random step count values.
    """
    conn = None
    cur = None
    try:
        conn = get_oracle_connection()
        cur = conn.cursor()

        now = datetime.now()
        data_to_insert = []

        for i in range(freq):
            steps_value = random.randint(min_steps, max_steps)
            data_to_insert.append((agent_id, steps_value, now))

        cur.executemany("""
            INSERT INTO AGENT_STEPS_RANDOM_DATA (agent_id, steps_count, created_at)
            VALUES (:1, :2, :3)
        """, data_to_insert)
        conn.commit()

        print(f"✅ Generated {freq} Step values for agent {agent_id}")
    except Exception as e:
        print("❌ Error generating Steps:", e)
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()

def generate_spo2_for_agent(agent_id: int, freq: int, min_spo2: int, max_spo2: int,typical_min: int, typical_max: int):
    """
    Divide 24 hours into `freq` intervals and insert random SpO2 values.
    """
    conn = None
    cur = None
    try:
        conn = get_oracle_connection()
        cur = conn.cursor()

        now = datetime.now()
        data_to_insert = []

        for i in range(freq):
            spo2_value = random.randint(min_spo2, max_spo2)
            typical_value = random.randint(typical_min, typical_max)
            data_to_insert.append((agent_id, spo2_value,typical_value, now))

        cur.executemany("""
            INSERT INTO AGENT_SPO2_RANDOM_DATA (agent_id, spo2_value,typical_value, created_at)
            VALUES (:1, :2, :3,:4)
        """, data_to_insert)
        conn.commit()

        print(f"✅ Generated {freq} SpO2 values for agent {agent_id}")
    except Exception as e:
        print("❌ Error generating SpO2:", e)
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()


# Fetch agents created today
# -------------------------------
def get_today_agents():
    conn = None
    cur = None
    try:
        conn = get_oracle_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT 
        a.id AS agent_id,
        a.hr_freq,
        CASE 
            WHEN a.heart_rate_label = 'Normal' THEN r.normal_range_min
            WHEN a.heart_rate_label = 'Low' THEN r.low_rhr_min
            WHEN a.heart_rate_label = 'High' THEN r.high_rhr
        END AS heart_rate_min,

        CASE 
            WHEN a.heart_rate_label = 'Normal' THEN r.normal_range_max
            WHEN a.heart_rate_label = 'Low' THEN r.low_rhr_max
            WHEN a.heart_rate_label = 'High' THEN 200
        END AS heart_rate_max,
       a.created_at
    FROM AGENTS a
    JOIN AGENT_HEART_RATE_RANGES r
        ON a.hr_range_id = r.id
    WHERE TRUNC(a.created_at) = TRUNC(SYSDATE) and a.status='active'
        """)
        result = cur.fetchall()
        print("gaya",result)
        return result
    except Exception as e:
        print("❌ Error fetching agents:", e)
        return []
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()
def get_today_agents_for_bp():
    """
    Fetch active agents created today and map BP label 
    to correct systolic/diastolic min/max range from AGENT_BP_RANGES.
    """
    conn = None
    cur = None
    try:
        conn = get_oracle_connection()
        cur = conn.cursor()

        # ✅ Fetch values based on agent.bp_label
        cur.execute("""
            SELECT 
                a.id AS agent_id,
                a.bp_freq,
                a.bp_label,
                CASE 
                    WHEN a.bp_label = 'Normal' THEN r.normal_sys_min
                    WHEN a.bp_label = 'Elevated' THEN r.elevated_sys_min
                    WHEN a.bp_label = 'Stage 1' THEN r.stage1_sys_min
                    WHEN a.bp_label = 'Stage 2' THEN r.stage2_sys_min
                    WHEN a.bp_label = 'Crisis' THEN r.crisis_sys_min
                    ELSE r.normal_sys_min
                END AS sys_min,

                CASE 
                    WHEN a.bp_label = 'Normal' THEN r.normal_sys_max
                    WHEN a.bp_label = 'Elevated' THEN r.elevated_sys_max
                    WHEN a.bp_label = 'Stage 1' THEN r.stage1_sys_max
                    WHEN a.bp_label = 'Stage 2' THEN r.stage2_sys_max
                    WHEN a.bp_label = 'Crisis' THEN r.crisis_sys_max
                    ELSE r.normal_sys_max
                END AS sys_max,

                CASE 
                    WHEN a.bp_label = 'Normal' THEN r.normal_dia_min
                    WHEN a.bp_label = 'Elevated' THEN r.elevated_dia_min
                    WHEN a.bp_label = 'Stage 1' THEN r.stage1_dia_min
                    WHEN a.bp_label = 'Stage 2' THEN r.stage2_dia_min
                    WHEN a.bp_label = 'Crisis' THEN r.crisis_dia_min
                    ELSE r.normal_dia_min
                END AS dia_min,

                CASE 
                    WHEN a.bp_label = 'Normal' THEN r.normal_dia_max
                    WHEN a.bp_label = 'Elevated' THEN r.elevated_dia_max
                    WHEN a.bp_label = 'Stage 1' THEN r.stage1_dia_max
                    WHEN a.bp_label = 'Stage 2' THEN r.stage2_dia_max
                    WHEN a.bp_label = 'Crisis' THEN r.crisis_dia_max
                    ELSE r.normal_dia_max
                END AS dia_max,

                a.created_at
            FROM AGENTS a
            JOIN AGENT_BP_RANGES r
                ON a.bp_range_id = r.id
            WHERE TRUNC(a.created_at) = TRUNC(SYSDATE)
              AND a.status = 'active'
        """)

        result = cur.fetchall()
        print("gaya_bp",result)
        # ✅ Debug print to verify fetched data
        print(f"Fetched {len(result)} agents for BP generation")
        for row in result:
            print("Agent:", row)

        return result

    except Exception as e:
        print("❌ Error fetching BP agents:", e)
        return []

    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()


def get_today_agents_for_steps():
    conn = None
    cur = None
    try:
        conn = get_oracle_connection()
        cur = conn.cursor()
        cur.execute("""
           SELECT 
    a.id AS agent_id,
    a.age,
    a.step_freq,
    a.step_label,
    CASE 
        WHEN a.step_label = 'Sedentary' THEN r.SEDENTARY_MIN
        WHEN a.step_label = 'Moderately Active' THEN r.MODERATELY_ACTIVE_MIN
        WHEN a.step_label = 'Highly Active' THEN r.HIGHLY_ACTIVE
    END AS step_min,
    CASE 
        WHEN a.step_label = 'Sedentary' THEN r.SEDENTARY_MAX
        WHEN a.step_label = 'Moderately Active' THEN r.MODERATELY_ACTIVE_MAX
        WHEN a.step_label = 'Highly Active' THEN r.HIGHLY_ACTIVE
    END AS step_max,
    a.created_at
FROM AGENTS a
JOIN STEP_RANGE_REFERENCE r
  ON a.age BETWEEN r.AGE_MIN AND r.AGE_MAX
WHERE TRUNC(a.created_at) = TRUNC(SYSDATE)
  AND a.status = 'active';
        """)
        return cur.fetchall()
    except Exception as e:
        print("❌ Error fetching Steps agents:", e)
        return []
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()

def get_today_agents_for_spo2():
    conn = None
    cur = None
    try:
        conn = get_oracle_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT 
                a.id AS agent_id,
                a.spo2_freq,
                a.spo2_label,
                CASE 
                    WHEN a.spo2_label = 'Normal' THEN r.spo2_min
                    WHEN a.spo2_label = 'Slight Low' THEN r.spo2_min
                    WHEN a.spo2_label = 'Low / Risk Zone' THEN r.spo2_min
                    WHEN a.spo2_label = 'Critical / Severe Risk' THEN r.spo2_min
                    ELSE r.spo2_min
                END AS spo2_min,

                CASE 
                    WHEN a.spo2_label = 'Normal' THEN r.spo2_max
                    WHEN a.spo2_label = 'Slight Low' THEN r.spo2_max
                    WHEN a.spo2_label = 'Low / Risk Zone' THEN r.spo2_max
                    WHEN a.spo2_label = 'Critical / Severe Risk' THEN r.spo2_max
                    ELSE r.spo2_max
                END AS spo2_max,

                CASE 
                    WHEN a.spo2_label = 'Normal' THEN r.typical_min
                    WHEN a.spo2_label = 'Slight Low' THEN r.typical_min
                    WHEN a.spo2_label = 'Low / Risk Zone' THEN r.typical_min
                    WHEN a.spo2_label = 'Critical / Severe Risk' THEN r.typical_min
                    ELSE r.typical_min
                END AS typical_min,

                CASE 
                    WHEN a.spo2_label = 'Normal' THEN r.typical_max
                    WHEN a.spo2_label = 'Slight Low' THEN r.typical_max
                    WHEN a.spo2_label = 'Low / Risk Zone' THEN r.typical_max
                    WHEN a.spo2_label = 'Critical / Severe Risk' THEN r.typical_max
                    ELSE r.typical_max
                END AS typical_max,
                a.created_at
            FROM AGENTS a
            JOIN AGENT_SPO2_RANGES r 
                ON a.spo2_range_id = r.id
            WHERE TRUNC(a.created_at) = TRUNC(SYSDATE)
              AND a.status = 'active'
        """)
        return cur.fetchall()

    except Exception as e:
        print("❌ Error fetching SpO2 agents:", e)
        return []
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()

# -------------------------------
# Job: Run every 5 minutes
# -------------------------------
# def cron_generate_today_hr_data():
#     print(f"\n⏰ Running cron job at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
#     agents = get_today_agents()
#     print("agents",agents)
#     if not agents:
#         print("No agents created today.")
#         return

#     for (agent_id, hr_freq, hr_min, hr_max) in agents:
#         if not hr_freq or hr_freq <= 0:
#             hr_freq = 5  # default fallback
#         if not hr_min or not hr_max:
#             hr_min, hr_max = 50, 90  # default HR range
#         generate_hr_for_agent(agent_id, hr_freq, hr_min, hr_max)
def cron_generate_today_hr_data():
    now = datetime.now()
    print(f"\n⏰ Running cron job at {now.strftime('%Y-%m-%d %H:%M:%S')}")

    agents = get_today_agents()
    if not agents:
        print("No agents created today.")
        return

    for (agent_id, hr_freq, hr_min, hr_max, created_at) in agents:
        # Default values
        if not hr_freq or hr_freq <= 0:
            hr_freq = 5
        if not hr_min or not hr_max:
            hr_min, hr_max = 50, 90

        # ✅ Start from agent's created_at, not midnight
        interval_hours = 24 / hr_freq
        schedule_times = [
            created_at + timedelta(hours=i * interval_hours)
            for i in range(hr_freq)
        ]

        print(f"\n🕒 Agent {agent_id} created at {created_at.strftime('%Y-%m-%d %H:%M:%S')}")
        print("📅 Scheduled times hr:", [t.strftime('%Y-%m-%d %H:%M') for t in schedule_times])

        # ✅ Check if current time is within ±2 minutes of a scheduled slot
        matched_slot = False
        for slot in schedule_times:
            diff_minutes = abs((now - slot).total_seconds() / 60)
            if diff_minutes <= 2:
                matched_slot = True
                break

        if matched_slot:
            print(f"✅ Running HR generation for Agent {agent_id} at {now.strftime('%H:%M')}")
            generate_hr_for_agent(agent_id, 1, hr_min, hr_max)
        else:
            print(f"⏭ Skipping Agent {agent_id} — not scheduled time yet")

def cron_generate_today_bp_data():
    now = datetime.now()
    print(f"\n⏰ Running BP cron job at {now.strftime('%Y-%m-%d %H:%M:%S')}")

    agents = get_today_agents_for_bp()
    print("agents",agents)
    if not agents:
        print("No agents created today for BP.")
        return

    for (agent_id, bp_freq, bp_label,sys_min, sys_max,dia_min,dia_max, created_at) in agents:
        if not bp_freq or bp_freq <= 0:
            bp_freq = 5
        if not sys_min or not sys_max:
            sys_min, sys_max = 110, 130
        dia_min, dia_max = 70, 90

        interval_hours = 24 / bp_freq
        schedule_times = [
            created_at + timedelta(hours=i * interval_hours)
            for i in range(bp_freq)
        ]

        matched_slot = False
        for slot in schedule_times:
            diff_minutes = abs((now - slot).total_seconds() / 60)
            if diff_minutes <= 2:  # run if current time is within ±2 minutes of slot
                matched_slot = True
                break
        print(f"\n🕒 Agent {agent_id} created at {created_at.strftime('%Y-%m-%d %H:%M:%S')}")
        print("📅 Scheduled times BP:", [t.strftime('%Y-%m-%d %H:%M') for t in schedule_times])
        if matched_slot:
            print(f"✅ Generating BP data for Agent {agent_id} at {now.strftime('%H:%M')}")
            generate_bp_for_agent(agent_id, 1, sys_min, sys_max, dia_min, dia_max)
        else:
            print(f"⏭ Skipping Agent {agent_id} — not scheduled time yet")

def cron_generate_today_steps_data():
    now = datetime.now()
    print(f"\n⏰ Running Steps cron job at {now.strftime('%Y-%m-%d %H:%M:%S')}")

    agents = get_today_agents_for_steps()
    if not agents:
        print("No agents created today for Steps.")
        return

    for (agent_id, steps_freq, created_at) in agents:
        if not steps_freq or steps_freq <= 0:
            steps_freq = 5

        interval_hours = 24 / steps_freq
        schedule_times = [
            created_at + timedelta(hours=i * interval_hours)
            for i in range(steps_freq)
        ]

        matched_slot = False
        for slot in schedule_times:
            diff_minutes = abs((now - slot).total_seconds() / 60)
            if diff_minutes <= 2:
                matched_slot = True
                break

        print(f"\n🕒 Agent {agent_id} created at {created_at.strftime('%Y-%m-%d %H:%M:%S')}")
        print("📅 Scheduled times Steps:", [t.strftime('%Y-%m-%d %H:%M') for t in schedule_times])

        if matched_slot:
            print(f"✅ Generating Steps data for Agent {agent_id} at {now.strftime('%H:%M')}")
            generate_steps_for_agent(agent_id, 1, 100, 1000)  # adjust range
        else:
            print(f"⏭ Skipping Agent {agent_id} — not scheduled time yet")

def cron_generate_today_spo2_data():
    now = datetime.now()
    print(f"\n⏰ Running SpO2 cron job at {now.strftime('%Y-%m-%d %H:%M:%S')}")

    agents = get_today_agents_for_spo2()
    if not agents:
        print("No agents created today for SpO2.")
        return

    for (agent_id, spo2_freq,spo2_label, spo2_min,spo2_max,typical_min,typical_max, created_at) in agents:
        if not spo2_freq or spo2_freq <= 0:
            spo2_freq = 5
        min_spo2 = spo2_min 
        max_spo2 = spo2_max 
        typical_min = typical_min 
        typical_max = typical_max  
        interval_hours = 24 / spo2_freq
        schedule_times = [
            created_at + timedelta(hours=i * interval_hours)
            for i in range(spo2_freq)
        ]

        matched_slot = False
        for slot in schedule_times:
            diff_minutes = abs((now - slot).total_seconds() / 60)
            if diff_minutes <= 2:
                matched_slot = True
                break

        print(f"\n🕒 Agent {agent_id} created at {created_at.strftime('%Y-%m-%d %H:%M:%S')}")
        print("📅 Scheduled times SpO2:", [t.strftime('%Y-%m-%d %H:%M') for t in schedule_times])

        if matched_slot:
            print(f"✅ Generating SpO2 data for Agent {agent_id} at {now.strftime('%H:%M')}")
            generate_spo2_for_agent(agent_id, 1, min_spo2, max_spo2,typical_min,typical_max)
        else:
            print(f"⏭ Skipping Agent {agent_id} — not scheduled time yet")


def update_agent_weights():
    """
    Auto-update agent weights based on each agent's settings.
    Randomly varies weight within (weight_changed_from, weight_changed_to)
    during the frequency period, and updates at the end of that period.
    """
    try:
        conn = get_oracle_connection()
        cur = conn.cursor()

        # Fetch all agents with weight config
        cur.execute("""
            SELECT id, weight, weight_changed_from, weight_changed_to, 
                   weight_change_type, weight_freq, created_at
            FROM agents
            WHERE weight IS NOT NULL AND weight_freq IS NOT NULL
        """)
        agents = cur.fetchall()
        today = datetime.now()

        for (agent_id, initial_weight, weight_from, weight_to, change_type, weight_freq, created_at) in agents:

            if not all([weight_from, weight_to, weight_freq]):
                continue

            change_type = (change_type or 'increase').lower()

            # Fetch last recorded entry for this agent
            cur.execute("""
                SELECT weight, created_date 
                FROM AGENT_WEIGHT_RANDOM_DATA 
                WHERE agent_id = :agent_id
                ORDER BY created_date DESC FETCH FIRST 1 ROWS ONLY
            """, {"agent_id": agent_id})
            last_entry = cur.fetchone()

            if last_entry:
                last_weight, last_date = last_entry
            else:
                # Insert first record if none exists
                cur.execute("""
                    INSERT INTO AGENT_WEIGHT_RANDOM_DATA (agent_id, weight, created_date)
                    VALUES (:agent_id, :weight, SYSDATE)
                """, {"agent_id": agent_id, "weight": initial_weight})
                conn.commit()
                last_weight = initial_weight
                last_date = created_at or today

            # Determine next update time window
            next_update_date = last_date + timedelta(days=weight_freq)
            is_end_of_period = today.date() >= next_update_date.date()

            # Generate random value within range
            random_value = round(random.uniform(weight_from, weight_to), 2)

            if not is_end_of_period:
                # Just simulate mid-period random variation (not committed)
                print(f"🌀 Agent {agent_id}: mid-period weight fluctuation = {random_value}")
                continue

            # End of period → perform actual update
            if change_type == 'increase':
                new_weight = last_weight + random_value
            elif change_type == 'decrease':
                new_weight = last_weight - random_value
            elif change_type == 'random':
                sign = random.choice([-1, 1])
                new_weight = last_weight + sign * random_value
            else:
                new_weight = last_weight + random_value  # default

            new_weight = round(new_weight, 2)

            # Insert new record
            cur.execute("""
                INSERT INTO AGENT_WEIGHT_RANDOM_DATA (agent_id, weight, created_date)
                VALUES (:agent_id, :weight, SYSDATE)
            """, {"agent_id": agent_id, "weight": new_weight})
            conn.commit()

            print(f"✅ Agent {agent_id}: end-of-period weight updated → {new_weight} lbs")

        print(f"\n[{today.strftime('%Y-%m-%d %H:%M:%S')}] ✅ All agents processed for weight updates.\n")

    except Exception as e:
        print(f"❌ Error updating agent weights: {e}")
        if 'conn' in locals():
            conn.rollback()
    finally:
        if 'cur' in locals():
            cur.close()
        if 'conn' in locals():
            conn.close()



def generate_steps_for_today_agents():
    conn = None
    cur = None
    try:
        conn = get_oracle_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT 
                a.id AS agent_id,
                a.age,
                a.step_freq,
                a.step_label,
                CASE 
                    WHEN a.step_label = 'Sedentary' THEN r.SEDENTARY_MIN
                    WHEN a.step_label = 'Moderately Active' THEN r.MODERATELY_ACTIVE_MIN
                    WHEN a.step_label = 'Highly Active' THEN r.HIGHLY_ACTIVE
                END AS step_min,
                CASE 
                    WHEN a.step_label = 'Sedentary' THEN r.SEDENTARY_MAX
                    WHEN a.step_label = 'Moderately Active' THEN r.MODERATELY_ACTIVE_MAX
                    WHEN a.step_label = 'Highly Active' THEN r.HIGHLY_ACTIVE
                END AS step_max,
                a.created_at
            FROM AGENTS a
            JOIN AGENT_STEP_RANGES r
              ON a.age BETWEEN r.AGE_MIN AND r.AGE_MAX
            WHERE TRUNC(a.created_at) = TRUNC(SYSDATE)
              AND a.status = 'active'
        """)

        agents = cur.fetchall()

        if not agents:
            print("ℹ️ No agents found for today's step generation.")
            return

        for (
            agent_id, age, step_freq, step_label,
            step_min, step_max, created_at
        ) in agents:

            if not step_freq or step_freq <= 0:
                print(f"⚠️ Skipping agent {agent_id} — invalid step_freq={step_freq}")
                continue

            if step_min is None or step_max is None:
                print(f"⚠️ Skipping agent {agent_id} — missing step range")
                continue

            # 1️⃣ Total steps within the agent’s range
            total_steps = random.randint(step_min, step_max)

            # 2️⃣ Generate random fractions that sum to 1.0
            random_fractions = [random.random() for _ in range(step_freq)]
            total_fraction = sum(random_fractions)
            normalized = [x / total_fraction for x in random_fractions]

            # 3️⃣ Distribute total steps across intervals
            distributed_steps = [int(total_steps * f) for f in normalized]

            # 4️⃣ Generate timestamps across 24 hours safely
            interval_minutes = (24 * 60) / step_freq
            base_time = created_at if created_at else datetime.now()

            timestamps = []
            for i in range(step_freq):
                try:
                    timestamps.append(base_time + timedelta(minutes=i * interval_minutes))
                except Exception:
                    timestamps.append(datetime.now() + timedelta(minutes=i * interval_minutes))

            # 5️⃣ Insert into random data table
            for steps, ts in zip(distributed_steps, timestamps):
                cur.execute("""
                    INSERT INTO AGENT_STEPS_RANDOM_DATA (agent_id, steps_count, created_at)
                    VALUES (:agent_id, :steps_count, :created_at)
                """, {
                    "agent_id": agent_id,
                    "steps_count": steps,
                    "created_at": ts
                })

            conn.commit()
            print(f"✅ Agent {agent_id}: {total_steps} total steps split into {step_freq} intervals.")

        print(f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] ✅ Step data generation completed successfully.\n")

    except Exception as e:
        print(f"❌ Error generating step data: {e}")
        if conn:
            conn.rollback()
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()


# -------------------------------
# FastAPI startup event
# -------------------------------
@app.on_event("startup")
def start_scheduler():
    scheduler.add_job(cron_generate_today_hr_data, "interval", minutes=5)
    scheduler.add_job(cron_generate_today_bp_data, "interval", minutes=5)
    scheduler.add_job(generate_steps_for_today_agents, "interval", minutes=1)
    scheduler.add_job(cron_generate_today_spo2_data, "interval", minutes=5)
    scheduler.add_job(update_agent_weights, "interval", minutes=5)
    scheduler.start()
    print("Scheduler started — runs every 1 minutes")

# -------------------------------
# FastAPI shutdown event
# -------------------------------
# @app.on_event("shutdown")
# def shutdown_scheduler():
#     scheduler.shutdown(wait=False)
#     print("Scheduler stopped")

# -------------------------------
# Optional API endpoint to trigger manually
# -------------------------------
# @app.post("/run-cron-now")
# def run_now():
#     cron_generate_today_hr_data()
#     return {"message": "Manual job triggered"}
