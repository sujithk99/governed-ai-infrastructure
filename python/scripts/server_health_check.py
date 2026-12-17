
# Server Health Check Automation

# Server inventory
servers = [
    {
        "name": "web-server-01",
        "cpu": 4,
        "memory": 8,
        "cpu_usage": 65,
        "status": "running"
    },
    {
        "name": "database-server-01",
        "cpu": 8,
        "memory": 16,
        "cpu_usage": 92,
        "status": "running"
    },
    {
        "name": "ai-server-01",
        "cpu": 16,
        "memory": 32,
        "cpu_usage": 30,
        "status": "stopped"
    }
]


# Function to check server health
def check_server_health(server):

    print("\nChecking:", server["name"])

    if server["status"] != "running":
        print("STATUS: Server is stopped")
        return

    print("STATUS: Server is running")

    if server["cpu_usage"] >= 90:
        print("ALERT: Critical CPU utilization")

    elif server["cpu_usage"] >= 75:
        print("WARNING: High CPU utilization")

    else:
        print("HEALTH: CPU utilization is normal")


# Main function
def main():

    print("INFRASTRUCTURE HEALTH MONITOR")
    print("--------------------------------")

    for server in servers:
        check_server_health(server)


# Execute program
if __name__ == "__main__":
    main()
