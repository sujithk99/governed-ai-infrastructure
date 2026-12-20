
import os
import requests

print("=" * 45)
print("INFRASTRUCTURE API AUTHENTICATION")
print("=" * 45)

# Read API key from environment variable
API_KEY = os.getenv("DEMO_API_KEY")

if not API_KEY:
    print("ERROR: API key not configured.")
    print("Set the DEMO_API_KEY environment variable.")
    raise SystemExit(1)

API_URL = "https://httpbin.org/bearer"

headers = {
    "Authorization": f"Bearer {API_KEY}"
}

try:
    print("\nAuthenticating with API...")

    response = requests.get(
        API_URL,
        headers=headers,
        timeout=10
    )

    print("HTTP Status:", response.status_code)

    if response.status_code == 200:
        print("Authentication: SUCCESS")

        data = response.json()
        print("Authenticated:", data.get("authenticated"))

    elif response.status_code == 401:
        print("Authentication: FAILED")

    else:
        print("Unexpected response:", response.status_code)

except requests.exceptions.RequestException as error:
    print("API connection error:", error)
