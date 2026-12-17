
# System Administration Automation Tool

import os
import platform
import psutil
import subprocess
from datetime import datetime

def system_information():

    print("\nSYSTEM INFORMATION")
    print("------------------")

    print("OS:", platform.system())
    print("Version:", platform.version())
    print("Machine:", platform.machine())
    print("User:", os.getenv("USERNAME"))
    print("Time:", datetime.now())


def resource_monitor():

    print("\nRESOURCE MONITOR")
    print("----------------")

    print("CPU:", psutil.cpu_percent(interval=1), "%")

    memory = psutil.virtual_memory()

    print("RAM Usage:", memory.percent, "%")
    print("Available RAM:",
          round(memory.available / (1024**3), 2), "GB")


def disk_monitor():

    print("\nDISK MONITOR")
    print("------------")

    disk = psutil.disk_usage("C:\\")

    print("Disk Usage:", disk.percent, "%")
    print("Free Space:",
          round(disk.free / (1024**3), 2), "GB")


def git_status():

    print("\nGIT STATUS")
    print("----------")

    project_dir = os.path.dirname(
        os.path.dirname(
            os.path.dirname(os.path.abspath(__file__))
        )
    )

    try:

        result = subprocess.run(
            ["git", "status", "--short", "--branch"],
            cwd=project_dir,
            capture_output=True,
            text=True,
            check=True
        )

        print(result.stdout)

    except (subprocess.CalledProcessError, FileNotFoundError) as error:

        print("Git check failed:", error)


def main():

    print("=" * 40)
    print("SYSTEM ADMINISTRATION AUTOMATION")
    print("=" * 40)

    system_information()

    resource_monitor()

    disk_monitor()

    git_status()

    print("\nAutomation completed successfully.")


if __name__ == "__main__":
    main()
