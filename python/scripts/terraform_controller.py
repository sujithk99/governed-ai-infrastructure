
import subprocess
import json
from pathlib import Path
from datetime import datetime, timezone


BASE_DIR = Path(__file__).resolve().parents[2]

TERRAFORM_DIR = BASE_DIR / "terraform" / "local-lab"

REPORT_DIR = BASE_DIR / "python" / "reports" / "terraform"

REPORT_FILE = REPORT_DIR / "terraform_execution_report.json"


class TerraformController:

    def __init__(self):

        self.results = []

        REPORT_DIR.mkdir(
            parents=True,
            exist_ok=True
        )

    def execute(self, command):

        print(f"\nExecuting: {' '.join(command)}")

        result = subprocess.run(
            command,
            cwd=TERRAFORM_DIR,
            capture_output=True,
            text=True,
            timeout=120
        )

        record = {
            "command": " ".join(command),
            "return_code": result.returncode,
            "status": (
                "SUCCESS"
                if result.returncode == 0
                else "FAILED"
            ),
            "output": result.stdout,
            "error": result.stderr
        }

        self.results.append(record)

        print("Status:", record["status"])

        if result.stdout:
            print(result.stdout)

        if result.returncode != 0:

            raise RuntimeError(
                f"Terraform command failed: "
                f"{' '.join(command)}\n{result.stderr}"
            )

        return record

    def run(self):

        print("=" * 60)
        print("PYTHON TERRAFORM AUTOMATION")
        print("=" * 60)

        commands = [
            ["terraform", "init", "-input=false"],
            ["terraform", "validate"],
            ["terraform", "plan", "-input=false"],
            ["terraform", "apply", "-auto-approve", "-input=false"]
        ]

        try:

            for command in commands:

                self.execute(command)

            overall_status = "SUCCESS"

        except Exception as error:

            overall_status = "FAILED"

            print("\nAUTOMATION ERROR:", error)

        report = {

            "timestamp": datetime.now(
                timezone.utc
            ).isoformat(),

            "terraform_directory": str(TERRAFORM_DIR),

            "overall_status": overall_status,

            "commands_executed": self.results

        }

        REPORT_FILE.write_text(
            json.dumps(report, indent=4),
            encoding="utf-8"
        )

        print("\n" + "=" * 60)
        print("TERRAFORM AUTOMATION SUMMARY")
        print("=" * 60)

        print("Commands executed:", len(self.results))

        print("Overall status:", overall_status)

        print("Report:", REPORT_FILE)

        return overall_status


def main():

    controller = TerraformController()

    status = controller.run()

    if status != "SUCCESS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
