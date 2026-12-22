
import json
from pathlib import Path
from datetime import datetime, timezone

from policy_engine import PolicyEngine


# ==========================================
# PROJECT CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[2]

POLICY_FILE = (
    BASE_DIR
    / "python"
    / "policies"
    / "remediation_policy.json"
)

REPORT_DIR = (
    BASE_DIR
    / "python"
    / "reports"
    / "agent"
)

REPORT_FILE = REPORT_DIR / "agent_decisions.json"


# ==========================================
# AGENT THRESHOLDS
# ==========================================

CPU_WARNING = 80
CPU_CRITICAL = 90

RAM_WARNING = 80
RAM_CRITICAL = 90

DISK_WARNING = 80
DISK_CRITICAL = 95


# ==========================================
# GOVERNED INFRASTRUCTURE AGENT
# ==========================================

class InfrastructureAgent:

    def __init__(self, policy_engine):

        self.policy_engine = policy_engine
        self.decisions = []

    def analyze_resource(self, resource, usage):

        print(f"\nAnalyzing {resource.upper()}...")

        if not isinstance(usage, (int, float)):
            raise ValueError(
                f"Invalid usage value for {resource}"
            )

        if not 0 <= usage <= 100:
            raise ValueError(
                f"{resource} usage must be between 0 and 100"
            )

        if resource == "cpu":
            warning = CPU_WARNING
            critical = CPU_CRITICAL

        elif resource == "ram":
            warning = RAM_WARNING
            critical = RAM_CRITICAL

        elif resource == "disk":
            warning = DISK_WARNING
            critical = DISK_CRITICAL

        else:
            raise ValueError(
                f"Unsupported resource: {resource}"
            )

        if usage >= critical:

            status = "CRITICAL"
            recommendation = (
                f"Investigate high {resource} utilization"
            )

        elif usage >= warning:

            status = "WARNING"
            recommendation = (
                f"Investigate elevated {resource} utilization"
            )

        else:

            status = "NORMAL"
            recommendation = "No action required"

        result = {
            "resource": resource,
            "usage_percent": usage,
            "status": status,
            "recommendation": recommendation
        }

        print(f"Usage: {usage}%")
        print(f"Status: {status}")
        print(f"Recommendation: {recommendation}")

        return result

    def analyze_service(self, service_name, service_status):

        print(f"\nAnalyzing service: {service_name}")

        if service_status not in ["active", "inactive", "failed"]:
            raise ValueError("Unsupported service status")

        if service_status == "active":

            result = {
                "service": service_name,
                "status": "HEALTHY",
                "recommendation": "No action required",
                "authorization": "NOT_REQUIRED"
            }

        else:

            allowed, reason = (
                self.policy_engine.is_action_allowed(
                    service_name
                )
            )

            if allowed:

                result = {
                    "service": service_name,
                    "status": "UNHEALTHY",
                    "recommendation": "Request service restart",
                    "authorization": "APPROVED_BY_POLICY",
                    "reason": reason
                }

            else:

                result = {
                    "service": service_name,
                    "status": "UNHEALTHY",
                    "recommendation": "Escalate for manual review",
                    "authorization": "BLOCKED_BY_POLICY",
                    "reason": reason
                }

        print(json.dumps(result, indent=4))

        return result

    def run(self, metrics):

        print("\n" + "=" * 60)
        print("GOVERNED INFRASTRUCTURE AGENT")
        print("=" * 60)

        print("\nStarting infrastructure analysis...")

        resource_results = []

        for resource, usage in metrics["resources"].items():

            result = self.analyze_resource(
                resource,
                usage
            )

            resource_results.append(result)

        service_results = []

        for service, status in metrics["services"].items():

            result = self.analyze_service(
                service,
                status
            )

            service_results.append(result)

        report = {
            "timestamp": datetime.now(
                timezone.utc
            ).isoformat(),

            "environment": "development",

            "agent": "infrastructure-decision-agent",

            "resource_analysis": resource_results,

            "service_analysis": service_results
        }

        REPORT_DIR.mkdir(
            parents=True,
            exist_ok=True
        )

        REPORT_FILE.write_text(
            json.dumps(report, indent=4),
            encoding="utf-8"
        )

        print("\n" + "=" * 60)
        print("AGENT DECISION SUMMARY")
        print("=" * 60)

        print(
            f"Resources analyzed: {len(resource_results)}"
        )

        print(
            f"Services analyzed: {len(service_results)}"
        )

        print("\nReport generated successfully.")

        print(f"Report location: {REPORT_FILE}")

        return report


# ==========================================
# MAIN PROGRAM
# ==========================================

def main():

    try:

        policy_engine = PolicyEngine(
            POLICY_FILE
        )

        agent = InfrastructureAgent(
            policy_engine
        )

        # Simulated infrastructure metrics
        # Used for testing the decision engine.

        test_metrics = {

            "resources": {
                "cpu": 92.0,
                "ram": 88.0,
                "disk": 97.0
            },

            "services": {
                "cron": "inactive",
                "ssh": "active"
            }
        }

        report = agent.run(
            test_metrics
        )

        print("\nAGENT EXECUTION COMPLETED")

        print(
            "Resource findings:",
            len(report["resource_analysis"])
        )

        print(
            "Service findings:",
            len(report["service_analysis"])
        )

    except (OSError, ValueError, KeyError, TypeError) as error:

        print(f"\nAGENT ERROR: {error}")

    except Exception as error:

        print(f"\nUNEXPECTED ERROR: {error}")


if __name__ == "__main__":
    main()
