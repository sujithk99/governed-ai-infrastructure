
import requests

API_ENDPOINTS = [
    "https://jsonplaceholder.typicode.com/posts/1",
    "https://jsonplaceholder.typicode.com/invalid-endpoint",
    "https://invalid-domain-example-12345.com"
]

print("=" * 50)
print("INFRASTRUCTURE API ERROR HANDLER")
print("=" * 50)

for url in API_ENDPOINTS:

    print("\nChecking:", url)

    try:
        response = requests.get(url, timeout=5)

        response.raise_for_status()

        print("STATUS: HEALTHY")
        print("HTTP CODE:", response.status_code)

    except requests.exceptions.Timeout:
        print("ERROR: Request timed out")

    except requests.exceptions.ConnectionError:
        print("ERROR: Connection failed")

    except requests.exceptions.HTTPError as error:
        print("ERROR: HTTP failure")
        print("DETAILS:", error)

    except requests.exceptions.RequestException as error:
        print("ERROR:", error)

print("\nAPI error handling completed.")
