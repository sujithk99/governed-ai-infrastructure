
# Python Infrastructure File Manager

from pathlib import Path
import json
import shutil
from datetime import datetime

# Project paths
PROJECT_DIR = Path(__file__).resolve().parents[2]

CONFIG_DIR = PROJECT_DIR / "python" / "config"

REPORT_DIR = PROJECT_DIR / "python" / "reports"

BACKUP_DIR = REPORT_DIR / "backups"

CONFIG_FILE = CONFIG_DIR / "servers.json"


# Function 1: Create directories
def create_directories():

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    BACKUP_DIR.mkdir(parents=True, exist_ok=True)

    print("Infrastructure directories created.")


# Function 2: Check configuration file
def check_config_file():

    if CONFIG_FILE.exists() and CONFIG_FILE.is_file():

        print("Configuration file found:", CONFIG_FILE.name)

        return True

    else:

        print("ERROR: Configuration file not found.")

        return False


# Function 3: Read server configuration
def read_server_config():

    with open(CONFIG_FILE, "r", encoding="utf-8") as file:

        data = json.load(file)

    return data


# Function 4: Generate infrastructure report
def generate_report(data):

    report_file = REPORT_DIR / "infrastructure_report.txt"

    with open(report_file, "w", encoding="utf-8") as file:

        file.write("INFRASTRUCTURE REPORT\n")
        file.write("=====================\n\n")

        file.write(f"Environment: {data['environment']}\n")
        file.write(f"Region: {data['region']}\n\n")

        for server in data["servers"]:

            file.write(f"Server: {server['name']}\n")
            file.write(f"CPU: {server['cpu']}\n")
            file.write(f"Memory: {server['memory']} GB\n")
            file.write(f"Status: {server['status']}\n")
            file.write("---------------------\n")

    print("Infrastructure report generated:", report_file)


# Function 5: Create report backup
def backup_report():

    report_file = REPORT_DIR / "infrastructure_report.txt"

    backup_file = BACKUP_DIR / "infrastructure_report_backup.txt"

    if report_file.exists():

        shutil.copy2(report_file, backup_file)

        print("Report backup created:", backup_file)

    else:

        print("ERROR: Report file does not exist.")


# Main function
def main():

    print("\nINFRASTRUCTURE FILE MANAGER")
    print("===========================\n")

    create_directories()

    if not check_config_file():
        return

    data = read_server_config()

    generate_report(data)

    backup_report()

    print("\nFile management completed.")


if __name__ == "__main__":

    main()
