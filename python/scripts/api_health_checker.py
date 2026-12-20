
import requests
from datetime import datetime


import requests
from datetime import datetime

API_ENDPOINTS = [
    "https://jsonplaceholder.typicode.com/posts/1",
    "https://jsonplaceholder.typicode.com/posts/2",
    "https://jsonplaceholder.typicode.com/users/1"
]

print("=" * 50)
print("INFRASTRUCTURE MULTI-API HEALTH CHECKER")
print("=" * 50)

for url in API_ENDPOINTS:

    print("\nChecking API:", url)

    try:
        response = requests.get(url, timeout=10)

        if response.status_code == 200:
            print("STATUS: HEALTHY")
            print("HTTP CODE:", response.status_code)

            data = response.json()

            if "title" in data:
                print("TITLE:", data["title"])

            elif "name" in data:
                print("NAME:", data["name"])

        else:
            print("STATUS: UNHEALTHY")
            print("HTTP CODE:", response.status_code)

    except requests.exceptions.RequestException as error:
        print("CONNECTION ERROR:", error)

print("\nMonitoring completed.")
print("Time:", datetime.now())
