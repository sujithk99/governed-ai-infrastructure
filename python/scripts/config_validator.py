
# Infrastructure Configuration Validator

import json
from pathlib import Path

# Locate configuration file
PROJECT_DIR = Path(__file__).resolve().parents[2]

CONFIG_FILE = (
    PROJECT_DIR / "python" / "config" / "servers.json"
)


# Function 1: Read configuration
def load_config():

    try:

        with open(CONFIG_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        print("Configuration file loaded successfully.")

        return data

    except FileNotFoundError:
        print("ERROR: Configuration file not found.")

    except PermissionError:
        print("ERROR: Permission denied.")

    except json.JSONDecodeError as error:
        print("ERROR: Invalid JSON configuration.")
        print("Details:", error)

    return None


# Function 2: Validate configuration
def validate_config(data):

    if not isinstance(data, dict):
        print("ERROR: Configuration must be a JSON object.")
        return False

    required_fields = ["environment", "region", "servers"]

    for field in required_fields:

        if field not in data:
            print("ERROR: Missing field:", field)
            return False

    if not isinstance(data["servers"], list) or not data["servers"]:
        print("ERROR: Servers must be a non-empty list.")
        return False

    required_server_fields = [
        "name",
        "cpu",
        "memory",
        "cpu_usage",
        "status"
    ]

    for server in data["servers"]:

        if not isinstance(server, dict):
            print("ERROR: Each server must be an object.")
            return False

        for field in required_server_fields:

            if field not in server:
                print(
                    "ERROR: Missing server field:",
                    field
                )
                return False

        if not isinstance(server["name"], str) or not server["name"].strip():
            print("ERROR: Invalid server name.")
            return False

        if type(server["cpu"]) is not int or server["cpu"] <= 0:
            print("ERROR: CPU must be a positive integer.")
            return False

        if type(server["memory"]) is not int or server["memory"] <= 0:
            print("ERROR: Memory must be a positive integer.")
            return False

        if (
            type(server["cpu_usage"]) not in (int, float)
            or not 0 <= server["cpu_usage"] <= 100
        ):
            print("ERROR: CPU usage must be between 0 and 100.")
            return False

        if server["status"] not in ("running", "stopped"):
            print("ERROR: Invalid server status.")
            return False

    print("All configuration checks passed.")

    return True


# Main function
def main():

    print("\nINFRASTRUCTURE CONFIGURATION VALIDATOR")
    print("--------------------------------------")

    data = load_config()

    if data is None:
        print("Validation failed.")
        return

    if validate_config(data):

        print("\nVALIDATION RESULT: SUCCESS")

        print("Environment:", data["environment"])
        print("Region:", data["region"])
        print("Total servers:", len(data["servers"]))

    else:

        print("\nVALIDATION RESULT: FAILED")


if __name__ == "__main__":
    main()
