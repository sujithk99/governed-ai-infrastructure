



import paramiko
import json
import re
from pathlib import Path
from datetime import datetime


# ==========================================
# CONFIGURATION
# ==========================================

HOST = "127.0.0.1"
PORT = 22
USERNAME = "thesusujith"

KEY_PATH = Path.home() / ".ssh" / "id_ed25519"

REPORT_PATH = Path("python/reports/remote_health_report.json")


# ==========================================
# SSH COMMAND EXECUTION
# ==========================================

def execute_command(ssh, command):

    stdin, stdout, stderr = ssh.exec_command(command)

    output = stdout.read().decode().strip()
    error = stderr.read().decode().strip()

    exit_code = stdout.channel.recv_exit_status()

    if exit_code != 0:
        raise RuntimeError(
            error or f"Command failed: {command}"
        )

    return output


# ==========================================
# RESOURCE STATUS
# ==========================================

def get_status(value, warning, critical):

    if value >= critical:
        return "CRITICAL"

    elif value >= warning:
        return "WARNING"

    return "NORMAL"


# ==========================================
# CPU CALCULATION
# ==========================================

def calculate_cpu_usage(cpu_output):

    match = re.search(
        r"([\d.]+)\s*id\b",
        cpu_output
    )

    if not match:
        raise ValueError(
            "Unable to parse CPU idle percentage"
        )

    idle = float(match.group(1))

    return round(100 - idle, 2)


# ==========================================
# RAM CALCULATION
# ==========================================

def calculate_ram_usage(memory_output):

    memory_line = next(
        (
            line for line in memory_output.splitlines()
            if line.strip().startswith("Mem:")
        ),
        None
    )

    if memory_line is None:
        raise ValueError("Memory information not found")

    values = memory_line.split()

    total_ram = int(values[1])
    used_ram = int(values[2])

    if total_ram <= 0:
        raise ValueError("Invalid total RAM")

    return round(
        (used_ram / total_ram) * 100,
        2
    )


# ==========================================
# DISK CALCULATION
# ==========================================

def calculate_disk_usage(disk_output):

    lines = disk_output.splitlines()

    if len(lines) < 2:
        raise ValueError("Disk information not found")

    values = lines[1].split()

    return float(
        values[4].replace("%", "")
    )


# ==========================================
# MAIN MONITORING FUNCTION
# ==========================================

def main():

    print("=" * 55)
    print("REMOTE INFRASTRUCTURE HEALTH MONITOR")
    print("=" * 55)

    ssh = paramiko.SSHClient()

    # Use existing trusted SSH host keys
    ssh.load_system_host_keys()

    report = {
        "server": HOST,
        "username": USERNAME,
        "timestamp": datetime.now().isoformat(),
        "connection": "FAILED"
    }

    try:

        print("\nConnecting to Ubuntu...")

        ssh.connect(
            hostname=HOST,
            port=PORT,
            username=USERNAME,
            key_filename=str(KEY_PATH),
            look_for_keys=False,
            allow_agent=False,
            timeout=10
        )

        print("SSH connection successful!")

        report["connection"] = "SUCCESS"

        # Remote Linux commands
        commands = {
            "hostname": "hostname",
            "operating_system": "uname -a",
            "uptime": "uptime",
            "cpu": "top -bn1 | grep 'Cpu(s)'",
            "memory": "free -b",
            "disk": "df -P /"
        }

        data = {}

        for name, command in commands.items():

            print(f"\nCollecting {name}...")

            data[name] = execute_command(
                ssh,
                command
            )

        # Calculate resource utilization
        cpu_usage = calculate_cpu_usage(
            data["cpu"]
        )

        ram_usage = calculate_ram_usage(
            data["memory"]
        )

        disk_usage = calculate_disk_usage(
            data["disk"]
        )

        # Evaluate thresholds
        cpu_status = get_status(
            cpu_usage, 80, 95
        )

        ram_status = get_status(
            ram_usage, 85, 95
        )

        disk_status = get_status(
            disk_usage, 85, 95
        )

        statuses = [
            cpu_status,
            ram_status,
            disk_status
        ]

        if "CRITICAL" in statuses:
            overall_status = "CRITICAL"

        elif "WARNING" in statuses:
            overall_status = "WARNING"

        else:
            overall_status = "HEALTHY"

        # Build health report
        report["health_data"] = {
            "hostname": data["hostname"],
            "operating_system": data["operating_system"],
            "uptime": data["uptime"],

            "cpu": {
                "usage_percent": cpu_usage,
                "status": cpu_status
            },

            "ram": {
                "usage_percent": ram_usage,
                "status": ram_status
            },

            "disk": {
                "usage_percent": disk_usage,
                "status": disk_status
            }
        }

        report["overall_status"] = overall_status

        # Display monitoring results
        print("\n" + "=" * 55)
        print("RESOURCE UTILIZATION")
        print("=" * 55)

        print(
            f"CPU Usage: {cpu_usage}% | {cpu_status}"
        )

        print(
            f"RAM Usage: {ram_usage}% | {ram_status}"
        )

        print(
            f"Disk Usage: {disk_usage}% | {disk_status}"
        )

        print("\nOVERALL INFRASTRUCTURE STATUS")
        print("-" * 40)

        print(overall_status)

    except Exception as error:

        report["overall_status"] = "ERROR"
        report["error"] = str(error)

        print("\nERROR:", error)

    finally:

        ssh.close()

        REPORT_PATH.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with open(
            REPORT_PATH,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                report,
                file,
                indent=4
            )

        print("\nSSH connection closed.")

        print("Health report generated.")

        print("Report location:", REPORT_PATH)


# ==========================================
# PROGRAM ENTRY POINT
# ==========================================

if __name__ == "__main__":
    main()
