
import requests

BASE_URL = "https://jsonplaceholder.typicode.com/posts"

print("=" * 45)
print("HTTP METHODS PRACTICAL")
print("=" * 45)

# GET - Retrieve data
print("\n1. GET REQUEST")

response = requests.get(f"{BASE_URL}/1", timeout=10)
print("Status:", response.status_code)
print("Response:", response.json())

# POST - Create data
print("\n2. POST REQUEST")

new_data = {
    "title": "Infrastructure Server",
    "body": "Automated server registration",
    "userId": 1
}

response = requests.post(
    BASE_URL,
    json=new_data,
    timeout=10
)

print("Status:", response.status_code)
print("Response:", response.json())

# PUT - Update data
print("\n3. PUT REQUEST")

update_data = {
    "id": 1,
    "title": "Updated Infrastructure Server",
    "body": "Server configuration updated",
    "userId": 1
}

response = requests.put(
    f"{BASE_URL}/1",
    json=update_data,
    timeout=10
)

print("Status:", response.status_code)

# DELETE - Delete data
print("\n4. DELETE REQUEST")

response = requests.delete(
    f"{BASE_URL}/1",
    timeout=10
)

print("Status:", response.status_code)

print("\nHTTP methods practical completed.")
