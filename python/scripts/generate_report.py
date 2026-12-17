
import psutil
from pathlib import Path
from datetime import datetime

PROJECT_DIR = Path(__file__).resolve().parents[2]

REPORT_DIR = PROJECT_DIR / "python" / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

REPORT_FILE = REPORT_DIR / "infrastructure_report.txt"


def get_status(value, warning, critical):

    if value >= critical:
        return "CRITICAL"

    elif value >= warning:
        return "WARNING"

    return "NORMAL"


def generate_report():

    cpu = psutil.cpu_percent(interval=1)
    ram = psutil.virtual_memory().percent
    disk = psutil.disk_usage("C:\\").percent

    report = f"""
INFRASTRUCTURE HEALTH REPORT
====================================

Report Generated: {datetime.now()}

SYSTEM RESOURCE UTILIZATION
------------------------------------

CPU Usage: {cpu}%
CPU Status: {get_status(cpu, 70, 90)}

RAM Usage: {ram}%
RAM Status: {get_status(ram, 75, 90)}

Disk Usage: {disk}%
Disk Status: {get_status(disk, 75, 90)}

OVERALL INFRASTRUCTURE STATUS
------------------------------------
"""

    usages = [
        get_status(cpu, 70, 90),
        get_status(ram, 75, 90),
        get_status(disk, 75, 90)
    ]

    if "CRITICAL" in usages:
        overall = "CRITICAL"

    elif "WARNING" in usages:
        overall = "WARNING"

    else:
        overall = "NORMAL"

    report += overall + "\n"
    report += "\nReport generation completed.\n"

    REPORT_FILE.write_text(report, encoding="utf-8")

    print(report)
    print("Report saved:", REPORT_FILE)


if __name__ == "__main__":
    generate_report()
