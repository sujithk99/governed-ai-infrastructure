

import json
import logging
from pathlib import Path
from datetime import datetime

# ==========================================
# PROJECT CONFIGURATION
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

REPORT_PATH = (
    PROJECT_ROOT / "python" / "reports"
    / "remote_health_report.json"
)

LOG_PATH = (
    PROJECT_ROOT / "python" / "logs"
    / "infrastructure_alerts.log"
)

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
# ALERT THRESHOLDS
# ==========================================

THRESHOLDS = {
    "cpu": {
        "warning": 80,
        "critical": 90
    },
    "ram": {
        "warning": 85,
        "critical": 95
    },
    "disk": {
        "warning": 85,
        "critical": 95
    }
}

# ==========================================
# SIMULATION MODE
# ==========================================

SIMULATION_MODE = False

SIMULATED_RESOURCES = {
    "cpu": 92.0,
    "ram": 88.0,
    "disk": 97.0
}

# ==========================================
# RESOURCE STATUS CHECKER
# ==========================================

def check_resource(resource, usage):

    limits = THRESHOLDS[resource]

    if usage >= limits["critical"]:
        return "CRITICAL"

    elif usage >= limits["warning"]:
        return "WARNING"

    return "NORMAL"


# ==========================================
# LOAD INFRASTRUCTURE REPORT
# ==========================================

def load_report():

    if not REPORT_PATH.exists():
        raise FileNotFoundError(
            f"Report not found: {REPORT_PATH}"
        )

    with open(REPORT_PATH, "r") as file:
        return json.load(file)


# ==========================================
# MAIN ALERT ENGINE
# ==========================================

def main():

    print("=" * 55)
    print("INFRASTRUCTURE ALERT ENGINE")
    print("=" * 55)

    try:

        if SIMULATION_MODE:

            print("\nSIMULATION MODE ENABLED")

            resources = SIMULATED_RESOURCES.copy()

        else:

            print("\nLIVE MONITORING MODE")

            report = load_report()

            health = report["health_data"]

            resources = {
                "cpu": float(
                    health["cpu"]["usage_percent"]
                ),
                "ram": float(
                    health["ram"]["usage_percent"]
                ),
                "disk": float(
                    health["disk"]["usage_percent"]
                )
            }

        alerts = []

        print("\nRESOURCE HEALTH ANALYSIS")
        print("-" * 55)

        # Analyze each resource

        for resource, usage in resources.items():

            status = check_resource(resource, usage)

            print(f"{resource.upper()} Usage: {usage}%")
            print(f"Status: {status}\n")

            if status == "CRITICAL":

                message = (
                    f"CRITICAL: {resource.upper()} "
                    f"usage reached {usage}%"
                )

                alerts.append(message)
                logging.critical(message)

            elif status == "WARNING":

                message = (
                    f"WARNING: {resource.upper()} "
                    f"usage reached {usage}%"
                )

                alerts.append(message)
                logging.warning(message)

            else:

                logging.info(
                    f"{resource.upper()} usage normal: {usage}%"
                )

        # ==================================
        # FINAL INFRASTRUCTURE STATUS
        # ==================================

        print("=" * 55)

        if any("CRITICAL" in alert for alert in alerts):

            overall_status = "CRITICAL"

        elif alerts:

            overall_status = "WARNING"

        else:

            overall_status = "HEALTHY"

        print("OVERALL STATUS:", overall_status)

        print("\nINFRASTRUCTURE ALERTS")

        if alerts:

            for alert in alerts:
                print(alert)

        else:

            print("No alerts detected.")

        print("=" * 55)

        logging.info(
            f"Alert analysis completed. "
            f"Overall status: {overall_status}"
        )

        print("\nAlert analysis completed.")
        print(f"Alert log: {LOG_PATH}")

    except (FileNotFoundError, json.JSONDecodeError, KeyError, TypeError, ValueError) as error:

        print("\nERROR:", error)
        logging.exception("Alert engine execution failed.")

    except Exception as error:

        print("\nUNEXPECTED ERROR:", error)
        logging.exception("Unexpected alert engine failure.")


# ==========================================
# APPLICATION ENTRY POINT
# ==========================================

if __name__ == "__main__":
    main()

