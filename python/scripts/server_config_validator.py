
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

CONFIG_PATH = (
    PROJECT_ROOT / "python" / "config" / "servers.json"
)


def main():

    print("=" * 55)
    print("MULTI-SERVER CONFIGURATION VALIDATOR")
    print("=" * 55)

    try:

        with open(CONFIG_PATH, "r") as file:
            config = json.load(file)

        servers = config["servers"]

        if not isinstance(servers, list):
            raise ValueError("Servers must be a list")

        print("\nConfiguration loaded successfully.")

        for server in servers:

            required_fields = [
                "server_id",
                "server_name",
                "host",
                "port",
                "username",
                "key_path",
                "environment",
                "region",
                "enabled"
            ]

            for field in required_fields:
                if field not in server:
                    raise ValueError(
                        f"Missing field: {field}"
                    )

            if not isinstance(server["enabled"], bool):
                raise ValueError(
                    f"Invalid enabled value: {server['server_id']}"
                )

            if not isinstance(server["port"], int):
                raise ValueError(
                    f"Invalid port: {server['server_id']}"
                )

            print("\nSERVER DETAILS")
            print("-" * 40)

            print("ID:", server["server_id"])
            print("Name:", server["server_name"])
            print("Host:", server["host"])
            print("Port:", server["port"])
            print("Username:", server["username"])
            print("Environment:", server["environment"])
            print("Region:", server["region"])
            print("Enabled:", server["enabled"])

        print("\nTotal servers:", len(servers))
        print("VALIDATION RESULT: SUCCESS")

    except (FileNotFoundError, json.JSONDecodeError,
            KeyError, ValueError) as error:

        print("VALIDATION FAILED:", error)


if __name__ == "__main__":
    main()
