
import paramiko
import logging
from pathlib import Path
from datetime import datetime

# ==========================================
# INFRASTRUCTURE SELF-HEALING ENGINE
# ==========================================

HOST = "127.0.0.1"
PORT = 22
USERNAME = "thesusujith"

KEY_PATH = Path.home() / ".ssh" / "id_ed25519"

LOG_DIR = Path("python/logs")
LOG_DIR.mkdir(parents=True, exist_ok=True)

LOG_FILE = LOG_DIR / "self_healing.log"

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# Controlled test service
SERVICE_NAME = "cron"


def execute_command(ssh, command):
    stdin, stdout, stderr = ssh.exec_command(command)

    output = stdout.read().decode().strip()
    error = stderr.read().decode().strip()

    exit_code = stdout.channel.recv_exit_status()

    return exit_code, output, error


def check_service(ssh):
    print("\nChecking service:", SERVICE_NAME)

    command = (
        f"systemctl is-active {SERVICE_NAME}"
    )

    code, output, error = execute_command(
        ssh, command
    )

    if code == 0 and output == "active":
        print("Service status: RUNNING")
        return True

    print("Service status: NOT RUNNING")
    return False


def remediate_service(ssh):
    print("\nAttempting service recovery...")

    # Only the explicitly configured test service
    # is eligible for remediation.
    if SERVICE_NAME != "cron":
        raise RuntimeError("Unauthorized service")

    command = (
        "sudo -n /usr/bin/systemctl restart cron"
    )

    code, output, error = execute_command(
        ssh, command
    )

    if code == 0:
        print("Restart command executed.")
        logging.info("Cron restart command executed.")
        return True

    print("Restart failed:", error or output)
    logging.error("Cron restart failed: %s", error or output)

    return False


def main():
    print("=" * 55)
    print("INFRASTRUCTURE SELF-HEALING ENGINE")
    print("=" * 55)

    ssh = paramiko.SSHClient()
    ssh.load_system_host_keys()

    try:
        print("\nConnecting to Ubuntu...")

        ssh.connect(
            hostname=HOST,
            port=PORT,
            username=USERNAME,
            key_filename=str(KEY_PATH),
            timeout=10,
            allow_agent=True,
            look_for_keys=True
        )

        print("SSH connection successful.")

        healthy = check_service(ssh)

        if healthy:
            print("\nNo remediation required.")
            logging.info("Cron service is healthy.")

        else:
            recovered = remediate_service(ssh)

            if recovered:
                print("\nVerifying service recovery...")

                healthy = check_service(ssh)

                if healthy:
                    print("\nRECOVERY SUCCESSFUL")
                    logging.info("Cron service recovered.")
                else:
                    print("\nRECOVERY FAILED")
                    logging.error("Cron recovery verification failed.")

            else:
                print("\nREMEDIATION FAILED")

        print("\nSelf-healing operation completed.")

    except Exception as exc:
        print("\nERROR:", exc)
        logging.exception("Self-healing engine error.")

    finally:
        ssh.close()


if __name__ == "__main__":
    main()
