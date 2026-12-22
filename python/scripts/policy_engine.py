
import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[2]

POLICY_FILE = BASE_DIR / "python" / "policies" / "remediation_policy.json"


class PolicyEngine:

    def __init__(self, policy_file):
        self.policy_file = Path(policy_file)
        self.policy = self.load_policy()

    def load_policy(self):
        print("\nLoading remediation policy...")

        if not self.policy_file.exists():
            raise FileNotFoundError(
                f"Policy file not found: {self.policy_file}"
            )

        with self.policy_file.open("r", encoding="utf-8") as file:
            policy = json.load(file)

        self.validate_policy(policy)

        print("Policy loaded successfully.")

        return policy

    def validate_policy(self, policy):

        required_fields = [
            "environment",
            "max_retries",
            "retry_delay_seconds",
            "command_timeout_seconds",
            "services"
        ]

        for field in required_fields:
            if field not in policy:
                raise ValueError(f"Missing policy field: {field}")

        if not isinstance(policy["max_retries"], int) or policy["max_retries"] < 0:
            raise ValueError("max_retries must be a non-negative integer")

        if not isinstance(policy["retry_delay_seconds"], (int, float)) or policy["retry_delay_seconds"] < 0:
            raise ValueError("retry_delay_seconds must be non-negative")

        if not isinstance(policy["command_timeout_seconds"], (int, float)) or policy["command_timeout_seconds"] <= 0:
            raise ValueError("command_timeout_seconds must be positive")

        if not isinstance(policy["services"], list):
            raise ValueError("services must be a list")

        allowed_criticality = {"low", "medium", "high", "critical"}
        seen_services = set()

        for service in policy["services"]:

            for field in [
                "name",
                "enabled",
                "criticality",
                "auto_remediate"
            ]:
                if field not in service:
                    raise ValueError(
                        f"Service configuration missing: {field}"
                    )

            name = service["name"]

            if not isinstance(name, str) or not name.strip():
                raise ValueError("Service name must be non-empty")

            if name in seen_services:
                raise ValueError(f"Duplicate service: {name}")

            seen_services.add(name)

            if not isinstance(service["enabled"], bool):
                raise ValueError(f"Invalid enabled value for {name}")

            if not isinstance(service["auto_remediate"], bool):
                raise ValueError(f"Invalid auto_remediate value for {name}")

            if service["criticality"] not in allowed_criticality:
                raise ValueError(f"Invalid criticality for {name}")

    def display_policy(self):

        print("\n" + "=" * 60)
        print("GOVERNED INFRASTRUCTURE POLICY ENGINE")
        print("=" * 60)

        print(f"Environment: {self.policy['environment']}")
        print(f"Maximum retries: {self.policy['max_retries']}")
        print(
            f"Retry delay: {self.policy['retry_delay_seconds']} seconds"
        )
        print(
            f"Command timeout: {self.policy['command_timeout_seconds']} seconds"
        )

        print("\nSERVICE PERMISSIONS")
        print("-" * 60)

        for service in self.policy["services"]:

            print(f"\nService: {service['name']}")
            print(f"Enabled: {service['enabled']}")
            print(f"Criticality: {service['criticality']}")
            print(
                f"Auto remediation: {service['auto_remediate']}"
            )

    def is_action_allowed(self, service_name):

        for service in self.policy["services"]:

            if service["name"] == service_name:

                if not service["enabled"]:
                    return False, "Service monitoring is disabled"

                if not service["auto_remediate"]:
                    return False, "Automatic remediation is not permitted"

                return True, "Remediation permitted by policy"

        return False, "Service not found in policy"

    def display_permissions(self):

        print("\nREMEDIATION AUTHORIZATION")
        print("-" * 60)

        for service in self.policy["services"]:

            allowed, reason = self.is_action_allowed(
                service["name"]
            )

            status = "APPROVED" if allowed else "BLOCKED"

            print(
                f"{service['name']}: {status} - {reason}"
            )


def main():

    try:
        engine = PolicyEngine(POLICY_FILE)

        engine.display_policy()
        engine.display_permissions()

        print("\nPolicy engine execution completed.")

    except (OSError, ValueError, json.JSONDecodeError) as error:
        print(f"\nPOLICY ENGINE ERROR: {error}")


if __name__ == "__main__":
    main()
