
# Server Inventory Automation

servers = [
    {
        "name": "web-server-01",
        "cpu": 4,
        "memory": 8,
        "status": "running"
    },
    {
        "name": "database-server-01",
        "cpu": 8,
        "memory": 16,
        "status": "running"
    },
    {
        "name": "ai-server-01",
        "cpu": 16,
        "memory": 32,
        "status": "stopped"
    }
]

print("INFRASTRUCTURE SERVER INVENTORY")
print("--------------------------------")

for server in servers:

    print("Server:", server["name"])
    print("CPU Cores:", server["cpu"])
    print("Memory:", server["memory"], "GB")
    print("Status:", server["status"])

    if server["status"] == "running":
        print("Health: Server is operational")
    else:
        print("Health: Server is not running")

    print("--------------------------------")
