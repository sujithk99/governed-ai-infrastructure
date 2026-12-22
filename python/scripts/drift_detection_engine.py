
import json
import logging
import subprocess
import time

from pathlib import Path
from datetime import datetime, timezone


BASE_DIR = Path(__file__).resolve().parents[2]

TERRAFORM_DIR = BASE_DIR / "terraform" / "local-lab"

REPORT_DIR = BASE_DIR / "python" / "reports" / "drift"

REPORT_FILE = REPORT_DIR / "drift_report.json"

AUDIT_FILE = REPORT_DIR / "drift_audit.jsonl"

MAX_RETRIES = 2
TIMEOUT = 120


REPORT_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(AUDIT_FILE, encoding="utf-8"),
        logging.StreamHandler()
    ]
)


def timestamp():
    return datetime.now(timezone.utc).isoformat()


def classify_plan_exit_code(code):

    if code == 0:
        return "NO_DRIFT"

    if code == 2:
        return "DRIFT_DETECTED"

    return "ERROR"


def execute(command):

    for attempt in range(MAX_RETRIES + 1):

        try:

            result = subprocess.run(
                command,
                cwd=TERRAFORM_DIR,
                capture_output=True,
                text=True,
                timeout=TIMEOUT
            )

            return result

        except subprocess.TimeoutExpired:

            logging.warning(
                "Command timeout. Retry %s",
                attempt + 1
            )

            if attempt == MAX_RETRIES:
                raise

            time.sleep(2 * (attempt + 1))


def main():

    print("=" * 60)
    print("GOVERNED INFRASTRUCTURE DRIFT DETECTION")
    print("=" * 60)

    report = {
        "timestamp": timestamp(),
        "drift_status": "UNKNOWN",
        "approval_status": "NOT_REQUIRED",
        "remediation_status": "NOT_EXECUTED"
    }

    plan_file = REPORT_DIR / "approved_remediation.tfplan"

    try:

        print("\nSTEP 1: TERRAFORM INITIALIZATION")

        init = execute([
            "terraform", "init", "-input=false"
        ])

        if init.returncode != 0:
            raise RuntimeError(init.stderr)

        print("Initialization successful.")

        print("\nSTEP 2: DRIFT DETECTION")

        plan = execute([
            "terraform",
            "plan",
            "-input=false",
            "-detailed-exitcode",
            f"-out={plan_file}"
        ])

        status = classify_plan_exit_code(
            plan.returncode
        )

        report["drift_status"] = status

        if status == "NO_DRIFT":

            print("No infrastructure drift detected.")

            report["remediation_status"] = "NOT_REQUIRED"

        elif status == "DRIFT_DETECTED":

            print("Infrastructure drift detected.")

            show = execute([
                "terraform",
                "show",
                "-no-color",
                str(plan_file)
            ])

            print(show.stdout)

            approval = input(
                "Approve remediation? (yes/no): "
            ).strip().lower()

            if approval == "yes":

                report["approval_status"] = "APPROVED"

                print("Applying approved plan...")

                apply = execute([
                    "terraform",
                    "apply",
                    "-input=false",
                    str(plan_file)
                ])

                if apply.returncode != 0:
                    raise RuntimeError(apply.stderr)

                report["remediation_status"] = "SUCCESS"

                print("Remediation successful.")

            else:

                report["approval_status"] = "DENIED"
                report["remediation_status"] = "BLOCKED"

                print("Remediation blocked.")

        else:

            raise RuntimeError(
                plan.stderr or "Terraform plan failed"
            )

        report["overall_status"] = "SUCCESS"

    except Exception as error:

        report["overall_status"] = "FAILED"
        report["error"] = str(error)

        logging.exception("Controller execution failed.")

    finally:

        report["completed_at"] = timestamp()

        REPORT_FILE.write_text(
            json.dumps(report, indent=4),
            encoding="utf-8"
        )

        if plan_file.exists():
            plan_file.unlink()

        print("\nFINAL SUMMARY")
        print("-" * 40)
        print("Drift:", report["drift_status"])
        print("Approval:", report["approval_status"])
        print("Remediation:", report["remediation_status"])
        print("Overall:", report["overall_status"])

        print("\nReport:", REPORT_FILE)
        print("Audit:", AUDIT_FILE)


if __name__ == "__main__":
    main()
