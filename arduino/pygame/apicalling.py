import datetime
import requests

BASE_URL = "http://api.weatherapi.com/v1"
API_KEY = "c19ded4d2b8945c2a9e93653262704"

HEADERS = {
    "Content-Type": "application/json"
}
def get_data(endpoint, params=None):
    if params is None:
        params = {}
    params["key"] = API_KEY
    response = requests.get(
        f"{BASE_URL}/{endpoint}",
        headers=HEADERS,
        params=params
    )
    response.raise_for_status()  # raises error on 4xx/5xx
    return response.json()

# POST request
def post_data(endpoint, payload):
    params = {"key": API_KEY}
    response = requests.post(
        f"{BASE_URL}/{endpoint}",
        headers=HEADERS,
        json=payload,
        params=params
    )
    response.raise_for_status()
    return response.json()

starttime = [13,17]
interval = [1,0]
x = datetime.datetime.now()
start = True 
hours = int(x.strftime("%H"))+1
Minute = int(x.strftime("%M"))
if hours == starttime[0] and Minute == starttime[1] and start:
    print("system initiating")
    location = "portsmouth"
    data = get_data("current.json", {"q": location})
    if "current" in data:
        pos = data["current"]["temp_c"]
    else:
        pos = -1
    print(pos)
    starttime = [starttime[0] + interval[0], starttime[1] + interval[1]]
    print(f"Next interval: {starttime}")