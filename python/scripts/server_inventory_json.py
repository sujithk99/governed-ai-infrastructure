
# JSON-Based Infrastructure Inventory

import json
from pathlib import Path

# Locate the JSON configuration file
config_file = (
    Path(__file__).resolve().parents[1]
    / "config"
    / "servers.json"
)

# Read JSON configuration
with open(config_file, "r", encoding="utf-8") as file:
    inventory = json.load(file)

# Display environment information
print("INFRASTRUCTURE INVENTORY")
print("------------------------")

print("Environment:", inventory["environment"])
print("Region:", inventory["region"])

# Access server list
servers = inventory["servers"]

print("\nTotal servers:", len(servers))

# Process each server
for server in servers:

    print("\nServer:", server["name"])
    print("CPU Cores:", server["cpu"])
    print("Memory:", server["memory"], "GB")
    print("CPU Usage:", server["cpu_usage"], "%")
    print("Status:", server["status"])

    if server["status"] == "running":
        print("Health: Operational")
    else:
        print("Health: Stopped")

print("\nInventory completed.")
