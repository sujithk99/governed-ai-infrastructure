
import requests
import json

API_URL = "https://jsonplaceholder.typicode.com/posts"

# Infrastructure server configuration
server_config = {
    "server_name": "web-server-01",
    "environment": "development",
    "region": "ap-south-1",
    "cpu": 4,
    "memory": 8,
    "status": "running"
}

print("=" * 45)
print("INFRASTRUCTURE JSON API HANDLER")
print("=" * 45)

# Convert Python dictionary to JSON
json_data = json.dumps(server_config, indent=4)

print("\nSERVER CONFIGURATION")
print(json_data)

try:
    response = requests.post(
        API_URL,
        json=server_config,
        timeout=10
    )

    print("\nAPI RESPONSE")
    print("HTTP Status:", response.status_code)

    response.raise_for_status()

    response_data = response.json()

    print("\nSERVER DETAILS RECEIVED")

    for key, value in response_data.items():
        print(f"{key}: {value}")

    print("\nJSON API operation completed.")

except requests.exceptions.RequestException as error:
    print("API ERROR:", error)
