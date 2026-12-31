
import os
import hashlib
import hmac
import secrets
from urllib.parse import parse_qs

import mysql.connector
import pandas as pd

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from sklearn.linear_model import LinearRegression

from weather import get_weather


app = FastAPI(title="Solar Energy Forecasting System")

templates = Jinja2Templates(directory="templates")

BATTERY_CAPACITY = 5


# =====================================
# DATABASE CONNECTION
# =====================================

def get_connection():

    password = os.getenv("MYSQL_PASSWORD")

    if not password:
        raise ValueError("MYSQL_PASSWORD environment variable not set")

    return mysql.connector.connect(
        host="localhost",
        user="root",
        password=password,
        database="solar_energy_db"
    )


# =====================================
# USER PASSWORD SECURITY
# =====================================

def hash_password(password):

    salt = secrets.token_hex(16)

    hashed = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        200000
    ).hex()

    return salt + "$" + hashed


def verify_password(password, stored_password):

    try:
        salt, old_hash = stored_password.split("$")

        new_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode(),
            salt.encode(),
            200000
        ).hex()

        return hmac.compare_digest(new_hash, old_hash)

    except (ValueError, AttributeError):
        return False


# =====================================
# USER SESSION
# =====================================

def create_session(user_id):

    secret = os.getenv("MYSQL_PASSWORD")

    if not secret:
        raise ValueError("MYSQL_PASSWORD not configured")

    user_id = str(user_id)

    signature = hmac.new(
        secret.encode(),
        user_id.encode(),
        hashlib.sha256
    ).hexdigest()

    return user_id + "." + signature


def get_logged_in_user(request: Request):

    token = request.cookies.get("solar_session")

    if not token:
        return None

    try:
        user_id, signature = token.split(".")

        secret = os.getenv("MYSQL_PASSWORD")

        if not secret:
            return None

        expected = hmac.new(
            secret.encode(),
            user_id.encode(),
            hashlib.sha256
        ).hexdigest()

        if hmac.compare_digest(signature, expected):
            return int(user_id)

    except (ValueError, AttributeError):
        return None

    return None


# =====================================
# USER REGISTRATION
# =====================================

@app.get("/register", response_class=HTMLResponse)
def register_page(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="register.html",
        context={}
    )


@app.post("/register")
async def register_user(request: Request):

    form = parse_qs((await request.body()).decode())

    name = form.get("name", [""])[0].strip()
    email = form.get("email", [""])[0].strip().lower()
    password = form.get("password", [""])[0]

    if not name or not email or len(password) < 8:
        raise HTTPException(
            status_code=400,
            detail="Please enter valid details. Password must be at least 8 characters."
        )

    connection = get_connection()
    cursor = connection.cursor()

    try:

        cursor.execute(
            """
            INSERT INTO users
            (name, email, password_hash)
            VALUES (%s, %s, %s)
            """,
            (name, email, hash_password(password))
        )

        connection.commit()

    except mysql.connector.IntegrityError:

        raise HTTPException(
            status_code=400,
            detail="Email already registered."
        )

    finally:

        cursor.close()
        connection.close()

    return RedirectResponse(
        "/login",
        status_code=303
    )


# =====================================
# USER LOGIN
# =====================================

@app.get("/login", response_class=HTMLResponse)
def login_page(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={}
    )


@app.post("/login")
async def login_user(request: Request):

    form = parse_qs((await request.body()).decode())

    email = form.get("email", [""])[0].strip().lower()
    password = form.get("password", [""])[0]

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:

        cursor.execute(
            "SELECT * FROM users WHERE email = %s",
            (email,)
        )

        user = cursor.fetchone()

    finally:

        cursor.close()
        connection.close()

    if not user or not verify_password(
        password,
        user["password_hash"]
    ):

        raise HTTPException(
            status_code=401,
            detail="Invalid email or password."
        )

    response = RedirectResponse(
        "/solar-choice",
        status_code=303
    )

    response.set_cookie(
        key="solar_session",
        value=create_session(user["id"]),
        httponly=True,
        samesite="lax"
    )

    return response


# =====================================
# SOLAR PANEL SELECTION
# =====================================

@app.get("/solar-choice", response_class=HTMLResponse)
def solar_choice_page(request: Request):

    if not get_logged_in_user(request):

        return RedirectResponse(
            "/login",
            status_code=303
        )

    return templates.TemplateResponse(
        request=request,
        name="solar_choice.html",
        context={}
    )


@app.post("/solar-choice")
async def save_solar_choice(request: Request):

    user_id = get_logged_in_user(request)

    if not user_id:

        return RedirectResponse(
            "/login",
            status_code=303
        )

    form = parse_qs((await request.body()).decode())

    has_solar = form.get("has_solar", [""])[0]

    if has_solar not in ("yes", "no"):

        raise HTTPException(
            status_code=400,
            detail="Please select whether solar panels are installed."
        )

    connection = get_connection()
    cursor = connection.cursor()

    try:

        cursor.execute(
            """
            UPDATE users
            SET has_solar = %s
            WHERE id = %s
            """,
            (1 if has_solar == "yes" else 0, user_id)
        )

        connection.commit()

    finally:

        cursor.close()
        connection.close()

    if has_solar == "yes":

        return RedirectResponse(
            "/dashboard",
            status_code=303
        )

    return RedirectResponse(
        "/schemes",
        status_code=303
    )


# =====================================
# GOVERNMENT SOLAR SCHEMES
# =====================================


@app.get("/schemes", response_class=HTMLResponse)
def schemes_page(request: Request):

    user_id = get_logged_in_user(request)

    if not user_id:
        return RedirectResponse(
            "/login",
            status_code=303
        )

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT has_solar FROM users WHERE id = %s",
            (user_id,)
        )

        user = cursor.fetchone()

    finally:
        cursor.close()
        connection.close()

    if not user:
        return RedirectResponse(
            "/login",
            status_code=303
        )

    if user["has_solar"]:
        return RedirectResponse(
            "/dashboard",
            status_code=303
        )

    return templates.TemplateResponse(
        request=request,
        name="schemes.html",
        context={}
    )

# =====================================
# LOGOUT
# =====================================

@app.get("/logout")
def logout():

    response = RedirectResponse(
        "/login",
        status_code=303
    )

    response.delete_cookie("solar_session")

    return response


# =====================================
# TRAIN MACHINE LEARNING MODEL
# =====================================

def train_model(user_id):

    connection = get_connection()

    try:

        df = pd.read_sql(
            """
            SELECT sunlight, temperature, solar_generation
            FROM solar_records
            WHERE user_id = %s
            """,
            connection,
            params=(user_id,)
        )

    finally:

        connection.close()

    if df.empty:
        raise ValueError("No solar records found")

    X = df[["sunlight", "temperature"]]
    y = df["solar_generation"]

    model = LinearRegression()
    model.fit(X, y)

    return model


def get_model(user_id):

    try:

        return train_model(user_id)

    except Exception as e:

        raise HTTPException(
            status_code=503,
            detail=f"Model training failed: {e}"
        )


# =====================================
# INPUT MODELS
# =====================================

class SolarInput(BaseModel):

    sunlight: float
    temperature: float


class EnergyInput(BaseModel):

    generation: float
    consumption: float


class SolarRecord(BaseModel):

    day: int
    sunlight: float
    temperature: float
    solar_generation: float
    consumption: float


# =====================================
# HOME
# =====================================

@app.get("/")
def home():

    return {
        "message": "Solar Energy System Running Successfully"
    }


# =====================================
# ABOUT
# =====================================

@app.get("/about")
def about():

    return {
        "project": "AI-Based Smart Solar Energy Forecasting and Optimization System",
        "purpose": "Solar Energy Forecasting and Optimization"
    }


# =====================================
# WEATHER
# =====================================

@app.get("/weather")
def weather_information():

    try:

        return get_weather()

    except Exception as e:

        raise HTTPException(
            status_code=503,
            detail=str(e)
        )


# =====================================
# PREDICTION
# =====================================

@app.post("/predict")
def predict(data: SolarInput, request: Request):

    user_id = get_logged_in_user(request)

    if not user_id:
        raise HTTPException(
            status_code=401,
            detail="Please log in first."
        )

    model = get_model(user_id)

    new_data = pd.DataFrame({
        "sunlight": [data.sunlight],
        "temperature": [data.temperature]
    })

    result = model.predict(new_data)

    predicted_energy = max(0.0, float(result[0]))

    return {
        "Predicted_Solar_Energy": round(predicted_energy, 2),
        "Unit": "kWh"
    }


# =====================================
# ENERGY COMPARISON
# =====================================

@app.post("/compare")
def compare_energy(data: EnergyInput):

    difference = data.generation - data.consumption

    if difference > 0:

        status = "Extra Solar Energy Available"
        suggestion = "Store surplus energy in battery."

    elif difference < 0:

        status = "Electricity Shortage"
        suggestion = "Reduce unnecessary electricity usage."

    else:

        status = "Energy Balanced"
        suggestion = "Energy usage is balanced."

    return {
        "generation": data.generation,
        "consumption": data.consumption,
        "difference": round(difference, 2),
        "status": status,
        "suggestion": suggestion
    }


# =====================================
# SAVE SOLAR RECORD
# =====================================

@app.post("/save-record")
def save_record(data: SolarRecord, request: Request):

    user_id = get_logged_in_user(request)

    if not user_id:
        raise HTTPException(
            status_code=401,
            detail="Please log in first."
        )

    connection = get_connection()
    cursor = connection.cursor()

    try:

        query = """
        INSERT INTO solar_records
        (user_id, day, sunlight, temperature, solar_generation, consumption)
        VALUES (%s, %s, %s, %s, %s, %s)
        """

        values = (
            user_id,
            data.day,
            data.sunlight,
            data.temperature,
            data.solar_generation,
            data.consumption
        )

        cursor.execute(query, values)

        connection.commit()

    finally:

        cursor.close()
        connection.close()

    return {
        "message": "Solar Record Saved Successfully"
    }


# =====================================
# GET SOLAR RECORDS
# =====================================

@app.get("/solar-records")
def get_solar_records(request: Request):

    user_id = get_logged_in_user(request)

    if not user_id:
        raise HTTPException(
            status_code=401,
            detail="Please log in first."
        )

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:

        cursor.execute(
            """
            SELECT *
            FROM solar_records
            WHERE user_id = %s
            ORDER BY id ASC
            """,
            (user_id,)
        )

        records = cursor.fetchall()

    finally:

        cursor.close()
        connection.close()

    return {
        "Total_Records": len(records),
        "Solar_Data": records
    }


# =====================================
# DASHBOARD
# =====================================

@app.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request):

    user_id = get_logged_in_user(request)

    if not user_id:
        return RedirectResponse("/login", status_code=303)

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:

        cursor.execute(
            """
            SELECT id, name, has_solar
            FROM users
            WHERE id = %s
            """,
            (user_id,)
        )

        user = cursor.fetchone()

        if not user:
            return RedirectResponse("/login", status_code=303)

        if not user["has_solar"]:
            return RedirectResponse("/schemes", status_code=303)

        cursor.execute(
            """
            SELECT *
            FROM solar_records
            WHERE user_id = %s
            ORDER BY id ASC
            """,
            (user_id,)
        )

        records = cursor.fetchall()

    finally:

        cursor.close()
        connection.close()

    weather_data = {
        "city": "Unavailable",
        "temperature": None,
        "humidity": None,
        "weather": "Weather data unavailable"
    }

    try:

        weather_data = get_weather()

    except Exception as e:

        print("Weather API Error:", e)

    if not records:

        return templates.TemplateResponse(
            request=request,
            name="index.html",
            context={
                "generation": 0,
                "consumption": 0,
                "prediction": 0,
                "difference": 0,
                "status": "No Data Available",
                "suggestion": "Please add solar records.",
                "days": [],
                "generation_data": [],
                "consumption_data": [],
                "total_generation": 0,
                "total_consumption": 0,
                "average_generation": 0,
                "highest_generation": 0,
                "battery_capacity": BATTERY_CAPACITY,
                "stored_energy": 0,
                "remaining_energy": 0,
                "energy_shortage": 0,
                "weather": weather_data,
                "user_name": user["name"]
            }
        )

    latest = records[-1]

    prediction_temperature = (
        weather_data["temperature"]
        if weather_data["temperature"] is not None
        else latest["temperature"]
    )

    new_data = pd.DataFrame({
        "sunlight": [latest["sunlight"]],
        "temperature": [prediction_temperature]
    })

    model = get_model(user_id)

    result = model.predict(new_data)

    predicted_generation = max(0.0, float(result[0]))

    generation = float(latest["solar_generation"])
    consumption = float(latest["consumption"])

    difference = predicted_generation - consumption

    stored_energy = 0.0
    remaining_energy = 0.0
    energy_shortage = 0.0

    if difference > 0:

        stored_energy = min(difference, BATTERY_CAPACITY)

        remaining_energy = difference - stored_energy

        status = "Extra Solar Energy Available"

        suggestion = (
            "Predicted surplus energy: "
            + str(round(difference, 2))
            + " kWh. Store "
            + str(round(stored_energy, 2))
            + " kWh in the battery."
        )

        if remaining_energy > 0:

            suggestion += (
                " Remaining surplus energy: "
                + str(round(remaining_energy, 2))
                + " kWh."
            )

    elif difference < 0:

        energy_shortage = abs(difference)

        status = "Electricity Shortage"

        suggestion = (
            "Predicted energy shortage: "
            + str(round(energy_shortage, 2))
            + " kWh. Reduce unnecessary electricity usage."
        )

    else:

        status = "Energy Balanced"

        suggestion = (
            "Predicted solar generation is equal to "
            "electricity consumption."
        )

    total_generation = round(
        sum(float(r["solar_generation"]) for r in records),
        2
    )

    total_consumption = round(
        sum(float(r["consumption"]) for r in records),
        2
    )

    average_generation = round(
        total_generation / len(records),
        2
    )

    highest_generation = max(
        float(r["solar_generation"]) for r in records
    )

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={

            "generation": round(generation, 2),
            "consumption": round(consumption, 2),

            "prediction": round(predicted_generation, 2),

            "difference": round(difference, 2),
            "status": status,
            "suggestion": suggestion,

            "days": [
                r["day"] for r in records
            ],

            "generation_data": [
                r["solar_generation"] for r in records
            ],

            "consumption_data": [
                r["consumption"] for r in records
            ],

            "total_generation": total_generation,
            "total_consumption": total_consumption,
            "average_generation": average_generation,
            "highest_generation": round(
                highest_generation,
                2
            ),

            "battery_capacity": BATTERY_CAPACITY,
            "stored_energy": round(stored_energy, 2),
            "remaining_energy": round(remaining_energy, 2),
            "energy_shortage": round(energy_shortage, 2),

            "weather": weather_data,
            "user_name": user["name"]
        }
    )
