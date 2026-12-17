
import logging
import psutil
from pathlib import Path
from datetime import datetime

# Project directories
PROJECT_DIR = Path(__file__).resolve().parents[2]

REPORT_DIR = PROJECT_DIR / "python" / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

LOG_FILE = REPORT_DIR / "infrastructure_monitor.log"


# Configure logging
logging.basicConfig(
    filename=str(LOG_FILE),
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    force=True
)


# CPU monitoring
def monitor_cpu():

    cpu = psutil.cpu_percent(interval=1)

    print(f"CPU Usage: {cpu}%")

    if cpu >= 90:
        logging.critical(f"Critical CPU usage: {cpu}%")
        print("CRITICAL: CPU usage is high")

    elif cpu >= 70:
        logging.warning(f"High CPU usage: {cpu}%")
        print("WARNING: CPU usage is high")

    else:
        logging.info(f"CPU usage normal: {cpu}%")
        print("CPU status: Normal")


# RAM monitoring
def monitor_ram():

    memory = psutil.virtual_memory()

    usage = memory.percent

    print(f"RAM Usage: {usage}%")

    if usage >= 90:
        logging.critical(f"Critical RAM usage: {usage}%")
        print("CRITICAL: RAM usage is high")

    elif usage >= 75:
        logging.warning(f"High RAM usage: {usage}%")
        print("WARNING: RAM usage is high")

    else:
        logging.info(f"RAM usage normal: {usage}%")
        print("RAM status: Normal")


# Disk monitoring
def monitor_disk():

    disk = psutil.disk_usage("C:\\")

    usage = disk.percent

    free_space = round(disk.free / (1024 ** 3), 2)

    print(f"Disk Usage: {usage}%")
    print(f"Free Space: {free_space} GB")

    if usage >= 90:
        logging.critical(f"Critical disk usage: {usage}%")
        print("CRITICAL: Disk usage is high")

    elif usage >= 75:
        logging.warning(f"High disk usage: {usage}%")
        print("WARNING: Disk usage is high")

    else:
        logging.info(f"Disk usage normal: {usage}%")
        print("Disk status: Normal")



import logging
import psutil
import time
from pathlib import Path
from datetime import datetime

PROJECT_DIR = Path(__file__).resolve().parents[2]
REPORT_DIR = PROJECT_DIR / "python" / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

LOG_FILE = REPORT_DIR / "infrastructure_monitor.log"

logging.basicConfig(
    filename=str(LOG_FILE),
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    force=True
)


def check_resource(name, usage, warning, critical):

    if usage >= critical:
        message = f"CRITICAL {name}: {usage}%"
        print(message)
        logging.critical(message)

    elif usage >= warning:
        message = f"WARNING {name}: {usage}%"
        print(message)
        logging.warning(message)

    else:
        message = f"{name} normal: {usage}%"
        print(message)
        logging.info(message)


def monitor():

    print("\nINFRASTRUCTURE CONTINUOUS MONITOR")
    print("=" * 40)

    while True:

        try:

            print("\nMonitoring time:", datetime.now())

            cpu = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage("C:\\")

            print("\nCPU:", cpu, "%")
            check_resource("CPU", cpu, 70, 90)

            print("\nRAM:", memory.percent, "%")
            check_resource("RAM", memory.percent, 75, 90)

            print("\nDisk:", disk.percent, "%")
            check_resource("Disk", disk.percent, 75, 90)

            logging.info("Monitoring cycle completed")

            print("\nNext check in 30 seconds.")

            time.sleep(30)

        except KeyboardInterrupt:

            print("\nMonitoring stopped by user.")
            logging.info("Monitoring stopped by user")
            break

        except Exception:

            logging.exception("Unexpected monitoring failure")
            print("Monitoring error. Check the log file.")
            break


if __name__ == "__main__":
    monitor()
