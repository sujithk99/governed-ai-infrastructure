
import json
import paramiko
import logging
from pathlib import Path
from datetime import datetime

# ==========================================
# PROJECT CONFIGURATION
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

CONFIG_PATH = PROJECT_ROOT / "python" / "config" / "servers.json"

REPORT_PATH = (
    PROJECT_ROOT / "python" / "reports"
    / "multi_server_health_report.json"
)

LOG_PATH = (
    PROJECT_ROOT / "python" / "logs"
    / "multi_server_monitor.log"
)

REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
LOG_PATH.parent.mkdir(parents=True, exist_ok=True)

# ==========================================
# LOGGING CONFIGURATION
# ==========================================

logging.basicConfig(
    filename=LOG_PATH,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    force=True
)

# ==========================================
# LOAD SERVER CONFIGURATION
# ==========================================

def load_servers():

    with open(CONFIG_PATH, "r", encoding="utf-8") as file:
        config = json.load(file)

    return [
        server for server in config["servers"]
        if server.get("enabled", False)
    ]


# ==========================================
# SSH COMMAND EXECUTION
# ==========================================

def execute_command(ssh, command):

    stdin, stdout, stderr = ssh.exec_command(
        command,
        timeout=20
    )

    exit_code = stdout.channel.recv_exit_status()

    output = stdout.read().decode().strip()
    error = stderr.read().decode().strip()

    if exit_code != 0:
        raise RuntimeError(error or f"Command failed: {command}")

    return output


# ==========================================
# COLLECT SERVER METRICS
# ==========================================

def collect_metrics(ssh):

    commands = {
        "hostname": "hostname",
        "uptime": "uptime -p",
        "cpu": "LC_ALL=C top -bn1 | awk '/Cpu\\(s\\)/ {print 100-$8; exit}'",
        "ram": "free | awk '/^Mem:/ {if ($2>0) print ($3/$2)*100}'",
        "disk": "df -P / | awk 'NR==2 {gsub(/%/, \"\", $5); print $5}'"
    }

    metrics = {}

    for name, command in commands.items():

        output = execute_command(ssh, command)

        if name in ("cpu", "ram", "disk"):
            metrics[name] = round(float(output), 2)
        else:
            metrics[name] = output

    return metrics


# ==========================================
# MONITOR INDIVIDUAL SERVER
# ==========================================

def monitor_server(server):

    server_id = server["server_id"]

    print(f"\nMonitoring: {server['server_name']}")

    ssh = paramiko.SSHClient()

    # Use previously trusted SSH host keys.
    ssh.load_system_host_keys()
    ssh.set_missing_host_key_policy(
        paramiko.RejectPolicy()
    )

    try:

        key_path = Path(server["key_path"]).expanduser()

        if not key_path.is_file():
            raise FileNotFoundError(
                f"SSH key not found: {key_path}"
            )

        ssh.connect(
            hostname=server["host"],
            port=server["port"],
            username=server["username"],
            key_filename=str(key_path),
            timeout=10,
            banner_timeout=10,
            auth_timeout=10
        )

        print("SSH connection: SUCCESS")

        metrics = collect_metrics(ssh)

        result = {
            "server_id": server_id,
            "server_name": server["server_name"],
            "host": server["host"],
            "environment": server["environment"],
            "region": server["region"],
            "connection": "SUCCESS",
            "timestamp": datetime.now().astimezone().isoformat(),
            "metrics": metrics
        }

        logging.info(
            "%s monitoring successful", server_id
        )

        print("Hostname:", metrics["hostname"])
        print("Uptime:", metrics["uptime"])
        print("CPU:", metrics["cpu"], "%")
        print("RAM:", metrics["ram"], "%")
        print("Disk:", metrics["disk"], "%")

        return result

    except Exception as error:

        logging.error(
            "%s monitoring failed: %s",
            server_id,
            error
        )

        print("MONITORING FAILED:", error)

        return {
            "server_id": server_id,
            "server_name": server["server_name"],
            "host": server["host"],
            "connection": "FAILED",
            "error": str(error),
            "timestamp": datetime.now().astimezone().isoformat()
        }

    finally:

        ssh.close()


# ==========================================
# MAIN MONITORING ENGINE
# ==========================================

def main():

    print("=" * 60)
    print("MULTI-SERVER INFRASTRUCTURE MONITOR")
    print("=" * 60)

    try:

        servers = load_servers()

        if not servers:
            print("No enabled servers found.")
            return

        results = []

        for server in servers:

            result = monitor_server(server)
            results.append(result)

        successful = sum(
            1 for item in results
            if item["connection"] == "SUCCESS"
        )

        failed = len(results) - successful

        overall_status = (
            "HEALTHY" if failed == 0 else
            "DEGRADED" if successful > 0 else
            "CRITICAL"
        )

        report = {
            "report_generated": datetime.now().astimezone().isoformat(),
            "total_servers": len(results),
            "successful_servers": successful,
            "failed_servers": failed,
            "overall_status": overall_status,
            "servers": results
        }

        with open(REPORT_PATH, "w", encoding="utf-8") as file:
            json.dump(report, file, indent=4)

        print("\n" + "=" * 60)
        print("CENTRALIZED INFRASTRUCTURE SUMMARY")
        print("=" * 60)

        print("Total servers:", len(results))
        print("Successful:", successful)
        print("Failed:", failed)
        print("Overall status:", overall_status)

        print("\nReport saved:", REPORT_PATH)
        print("Monitoring completed.")

        logging.info(
            "Monitoring completed. Overall status: %s",
            overall_status
        )

    except Exception as error:

        print("MONITORING ENGINE ERROR:", error)
        logging.exception("Monitoring engine failed.")


if __name__ == "__main__":
    main()
