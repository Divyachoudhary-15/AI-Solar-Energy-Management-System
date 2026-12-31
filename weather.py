
import requests
import os


CITY = "Burhanpur"


def get_weather():

    API_KEY = os.getenv("OPENWEATHER_API_KEY")

    if not API_KEY:
        raise ValueError("OpenWeather API key not found!")

    url = "https://api.openweathermap.org/data/2.5/weather"

    params = {
        "q": CITY,
        "appid": API_KEY,
        "units": "metric"
    }

    try:

        response = requests.get(
            url,
            params=params,
            timeout=60
        )

        response.raise_for_status()

        data = response.json()

        weather_data = {
            "city": data["name"],
            "temperature": data["main"]["temp"],
            "humidity": data["main"]["humidity"],
            "weather": data["weather"][0]["description"]
        }

        return weather_data

    except requests.exceptions.Timeout:
        raise Exception("Weather API timed out. Please try again.")

    except requests.exceptions.RequestException as e:
        raise Exception(f"Weather API Error: {e}")


if __name__ == "__main__":

    try:

        weather = get_weather()

        print("===== WEATHER INFORMATION =====")
        print("City:", weather["city"])
        print("Temperature:", weather["temperature"], "°C")
        print("Humidity:", weather["humidity"], "%")
        print("Weather:", weather["weather"])

    except Exception as e:

        print("Error:", e)
