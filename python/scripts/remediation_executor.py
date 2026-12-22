
import json
import time
import logging
from pathlib import Path
from datetime import datetime, timezone

import paramiko

from policy_engine import PolicyEngine


# ==========================================
# CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[2]

POLICY_FILE = BASE_DIR / "python" / "policies" / "remediation_policy.json"

REPORT_DIR = BASE_DIR / "python" / "reports" / "remediation"

AUDIT_FILE = REPORT_DIR / "remediation_audit.jsonl"

HOST = "127.0.0.1"
PORT = 22
USERNAME = "thesusujith"

KEY_PATH = Path.home() / ".ssh" / "id_ed25519"


# ==========================================
# ALLOWED OPERATIONS
# ==========================================

ALLOWED_COMMANDS = {
    "cron": {
        "restart": "sudo -n /usr/bin/systemctl restart cron",
        "verify": "systemctl is-active cron"
    }
}


# ==========================================
# AUDIT LOGGING
# ==========================================

REPORT_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    filename=str(AUDIT_FILE),
    level=logging.INFO,
    format="%(message)s"
)


def audit(event):

    event["timestamp"] = datetime.now(
        timezone.utc
    ).isoformat()

    logging.info(json.dumps(event))

    print("AUDIT:", event)


# ==========================================
# SSH CONNECTION
# ==========================================

def connect_ssh():

    if not KEY_PATH.exists():
        raise FileNotFoundError(
            f"SSH private key not found: {KEY_PATH}"
        )

    ssh = paramiko.SSHClient()

    ssh.load_system_host_keys()

    ssh.set_missing_host_key_policy(
        paramiko.RejectPolicy()
    )

    ssh.connect(
        hostname=HOST,
        port=PORT,
        username=USERNAME,
        key_filename=str(KEY_PATH),
        timeout=10,
        banner_timeout=10,
        auth_timeout=10,
        allow_agent=False,
        look_for_keys=False
    )

    return ssh


# ==========================================
# COMMAND EXECUTION
# ==========================================

def execute_command(ssh, command, timeout):

    stdin, stdout, stderr = ssh.exec_command(
        command,
        timeout=timeout,
        get_pty=False
    )

    exit_code = stdout.channel.recv_exit_status()

    output = stdout.read().decode(
        "utf-8", errors="replace"
    ).strip()

    error = stderr.read().decode(
        "utf-8", errors="replace"
    ).strip()

    return exit_code, output, error


# ==========================================
# REMEDIATION ENGINE
# ==========================================

class RemediationExecutor:

    def __init__(self, policy_engine):

        self.policy_engine = policy_engine

        self.policy = policy_engine.policy

        self.max_retries = self.policy[
            "max_retries"
        ]

        self.retry_delay = self.policy[
            "retry_delay_seconds"
        ]

        self.timeout = self.policy[
            "command_timeout_seconds"
        ]

    def remediate(self, service_name):

        print("\n" + "=" * 60)
        print("GOVERNED REMEDIATION EXECUTOR")
        print("=" * 60)

        print(f"Target service: {service_name}")

        # Authorization check

        allowed, reason = (
            self.policy_engine.is_action_allowed(
                service_name
            )
        )

        if not allowed:

            print(f"\nACTION BLOCKED: {reason}")

            audit({
                "service": service_name,
                "action": "restart",
                "status": "BLOCKED",
                "reason": reason
            })

            return False

        # Command allowlist check

        if service_name not in ALLOWED_COMMANDS:

            print("\nACTION BLOCKED: Command not allowlisted")

            audit({
                "service": service_name,
                "status": "BLOCKED",
                "reason": "Command not allowlisted"
            })

            return False

        commands = ALLOWED_COMMANDS[service_name]

        ssh = None

        try:

            print("\nConnecting to Ubuntu...")

            ssh = connect_ssh()

            print("SSH connection successful.")

            # Verify service before remediation

            print("\nChecking service status...")

            code, output, error = execute_command(
                ssh,
                commands["verify"],
                self.timeout
            )

            if code == 0 and output == "active":

                print("Service is already RUNNING.")

                audit({
                    "service": service_name,
                    "status": "HEALTHY",
                    "action": "NO_REMEDIATION_REQUIRED"
                })

                return True

            print(f"Service status: {output or 'UNKNOWN'}")

            # Controlled retry loop

            for attempt in range(1, self.max_retries + 1):

                print(
                    f"\nRecovery attempt {attempt}/{self.max_retries}"
                )

                audit({
                    "service": service_name,
                    "action": "restart",
                    "attempt": attempt,
                    "status": "STARTED"
                })

                try:

                    code, output, error = execute_command(
                        ssh,
                        commands["restart"],
                        self.timeout
                    )

                    if code != 0:

                        print(f"Restart failed: {error}")

                    else:

                        print("Restart command executed.")

                        time.sleep(2)

                        # Verify recovery

                        code, output, error = execute_command(
                            ssh,
                            commands["verify"],
                            self.timeout
                        )

                        if code == 0 and output == "active":

                            print("\nRECOVERY SUCCESSFUL")

                            audit({
                                "service": service_name,
                                "attempt": attempt,
                                "status": "RECOVERY_SUCCESSFUL"
                            })

                            return True

                        print("Service is still not active.")

                except (OSError, paramiko.SSHException) as error:

                    print(f"Execution error: {error}")

                    audit({
                        "service": service_name,
                        "attempt": attempt,
                        "status": "ERROR",
                        "reason": str(error)
                    })

                    if attempt < self.max_retries:
                        if ssh:
                            ssh.close()
                        ssh = connect_ssh()

                if attempt < self.max_retries:

                    print(
                        f"Waiting {self.retry_delay} seconds..."
                    )

                    time.sleep(self.retry_delay)

            print("\nREMEDIATION FAILED")

            audit({
                "service": service_name,
                "status": "FAILED",
                "reason": "Maximum retry limit reached"
            })

            return False

        except (OSError, paramiko.SSHException) as error:

            print(f"\nSSH OR EXECUTION ERROR: {error}")

            audit({
                "service": service_name,
                "status": "ERROR",
                "reason": str(error)
            })

            return False

        finally:

            if ssh:
                ssh.close()

            print("\nRemediation execution completed.")


# ==========================================
# MAIN PROGRAM
# ==========================================

def main():

    print("=" * 60)
    print("GOVERNED INFRASTRUCTURE REMEDIATION")
    print("=" * 60)

    try:

        policy_engine = PolicyEngine(POLICY_FILE)

        executor = RemediationExecutor(
            policy_engine
        )

        # Only cron is configured for automatic recovery.
        result = executor.remediate("cron")

        print("\nFINAL RESULT:")

        print(
            "SUCCESS" if result else "FAILED OR BLOCKED"
        )

        print(f"\nAudit file: {AUDIT_FILE}")

    except Exception as error:

        print(f"\nSYSTEM ERROR: {error}")

        audit({
            "status": "SYSTEM_ERROR",
            "reason": str(error)
        })


if __name__ == "__main__":
    main()
