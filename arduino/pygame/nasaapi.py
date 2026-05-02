import requests
nasaids = ["iss074e0503702"]
BASE_URL = "https://images-api.nasa.gov/metadata"
API_KEY = "8f15e26b-f8fd-4a1b-a661-73cfa9349422"
HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

# GET request
def get_data(endpoint, params=None):
    response = requests.get(
        f"{BASE_URL}/{endpoint}",
        headers=HEADERS,
        params=params
    )
    response.raise_for_status()  # raises error on 4xx/5xx
    return response.json()

# POST request
def post_data(endpoint, payload):
    response = requests.post(
        f"{BASE_URL}/{endpoint}",
        headers=HEADERS,
        json=payload
    )
    response.raise_for_status()
    return response.json()

# Example usage
if __name__ == "__main__":
    # GET
    for nasa_id in nasaids:
        data = get_data("metadata", params={"nasa_id": nasa_id})
        print(data)