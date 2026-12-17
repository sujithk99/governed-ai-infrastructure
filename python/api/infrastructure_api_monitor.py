
import requests
import json
import logging
import time

from datetime import datetime
from pathlib import Path

# Project directories
BASE_DIR = Path(__file__).resolve().parents[2]

REPORT_DIR = BASE_DIR / "python" / "reports"
LOG_DIR = BASE_DIR / "python" / "logs"

REPORT_DIR.mkdir(parents=True, exist_ok=True)
LOG_DIR.mkdir(parents=True, exist_ok=True)

# Logging configuration
logging.basicConfig(
    filename=LOG_DIR / "api_monitor.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# API endpoints
API_ENDPOINTS = {
    "posts_api": "https://jsonplaceholder.typicode.com/posts/1",
    "users_api": "https://jsonplaceholder.typicode.com/users/1",
    "comments_api": "https://jsonplaceholder.typicode.com/comments/1"
}

results = []

print("=" * 50)
print("INFRASTRUCTURE API MONITORING SYSTEM")
print("=" * 50)

for name, url in API_ENDPOINTS.items():

    print(f"\nChecking: {name}")

    start_time = time.perf_counter()

    result = {
        "service": name,
        "url": url,
        "status": "UNKNOWN",
        "http_code": None,
        "response_time_ms": None,
        "checked_at": datetime.now().isoformat()
    }

    try:
        response = requests.get(url, timeout=10)

        response_time = round(
            (time.perf_counter() - start_time) * 1000, 2
        )

        result["http_code"] = response.status_code
        result["response_time_ms"] = response_time

        response.raise_for_status()

        result["status"] = "HEALTHY"

        logging.info(
            "%s HEALTHY - HTTP %s - %.2f ms",
            name, response.status_code, response_time
        )

        print("Status: HEALTHY")
        print("HTTP Code:", response.status_code)
        print("Response Time:", response_time, "ms")

    except requests.exceptions.Timeout:
        result["status"] = "TIMEOUT"
        logging.error("%s request timed out", name)
        print("ERROR: Request timed out")

    except requests.exceptions.ConnectionError:
        result["status"] = "CONNECTION_FAILED"
        logging.error("%s connection failed", name)
        print("ERROR: Connection failed")

    except requests.exceptions.HTTPError:
        result["status"] = "HTTP_ERROR"
        logging.error(
            "%s HTTP failure: %s",
            name, result["http_code"]
        )
        print("ERROR: HTTP", result["http_code"])

    except requests.exceptions.RequestException as error:
        result["status"] = "REQUEST_FAILED"
        logging.error("%s: %s", name, error)
        print("ERROR:", error)

    results.append(result)

# Calculate overall health
healthy_count = sum(
    item["status"] == "HEALTHY"
    for item in results
)

overall_status = (
    "HEALTHY"
    if healthy_count == len(results)
    else "DEGRADED"
)

# Generate report
report = {
    "report_generated": datetime.now().isoformat(),
    "overall_status": overall_status,
    "total_apis": len(results),
    "healthy_apis": healthy_count,
    "failed_apis": len(results) - healthy_count,
    "api_results": results
}

report_file = REPORT_DIR / "api_health_report.json"

with report_file.open("w", encoding="utf-8") as file:
    json.dump(report, file, indent=4)

logging.info(
    "Monitoring completed. Overall status: %s",
    overall_status
)

print("\n" + "=" * 50)
print("OVERALL INFRASTRUCTURE API STATUS")
print("=" * 50)

print("Total APIs:", len(results))
print("Healthy APIs:", healthy_count)
print("Failed APIs:", len(results) - healthy_count)
print("Overall Status:", overall_status)

print("\nReport saved:", report_file)
print("API monitoring completed.")
