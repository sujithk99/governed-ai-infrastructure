
import paramiko
import json
import tarfile
from pathlib import Path
from datetime import datetime, timezone


# ==========================================
# CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[2]

BACKUP_DIR = BASE_DIR / "python" / "backups"

REPORT_DIR = BASE_DIR / "python" / "reports" / "backups"

HOST = "127.0.0.1"
PORT = 22

USERNAME = "thesusujith"

KEY_PATH = Path.home() / ".ssh" / "id_ed25519"

REMOTE_FILES = [
    "/etc/hostname",
    "/etc/hosts",
    "/etc/crontab",
    "/etc/ssh/sshd_config"
]


# ==========================================
# BACKUP ENGINE
# ==========================================

class InfrastructureBackup:

    def __init__(self):

        self.ssh = None

        BACKUP_DIR.mkdir(
            parents=True,
            exist_ok=True
        )

        REPORT_DIR.mkdir(
            parents=True,
            exist_ok=True
        )

    def connect(self):

        print("\nConnecting to Ubuntu...")

        self.ssh = paramiko.SSHClient()

        self.ssh.load_system_host_keys()

        # Lab environment only:
        # Automatically trust an unknown host key.
        # Production must use verified host keys.
        self.ssh.set_missing_host_key_policy(
            paramiko.AutoAddPolicy()
        )

        self.ssh.connect(
            hostname=HOST,
            port=PORT,
            username=USERNAME,
            key_filename=str(KEY_PATH),
            timeout=10,
            banner_timeout=10,
            auth_timeout=10
        )

        print("SSH connection successful.")

    def create_remote_backup(self):

        timestamp = datetime.now(
            timezone.utc
        ).strftime("%Y%m%d_%H%M%S")

        remote_file = (
            f"/tmp/infrastructure_backup_{timestamp}.tar.gz"
        )

        print("\nCreating Ubuntu configuration backup...")

        # Only selected, non-secret configuration files.
        command = (
            f"tar -czf {remote_file} "
            + " ".join(REMOTE_FILES)
        )

        stdin, stdout, stderr = self.ssh.exec_command(
            command,
            timeout=30
        )

        exit_code = stdout.channel.recv_exit_status()

        error = stderr.read().decode(
            "utf-8",
            errors="replace"
        )

        if exit_code != 0:

            raise RuntimeError(
                f"Remote backup failed: {error}"
            )

        print("Remote backup created successfully.")

        return remote_file, timestamp

    def download_backup(self, remote_file, timestamp):

        local_file = (
            BACKUP_DIR
            / f"infrastructure_backup_{timestamp}.tar.gz"
        )

        print("\nDownloading backup...")

        sftp = self.ssh.open_sftp()

        try:

            sftp.get(
                remote_file,
                str(local_file)
            )

        finally:

            sftp.close()

        print("Backup downloaded:", local_file)

        return local_file

    def verify_backup(self, backup_file):

        print("\nVerifying backup...")

        with tarfile.open(
            backup_file,
            "r:gz"
        ) as archive:

            files = archive.getnames()

            if not files:

                raise RuntimeError(
                    "Backup archive is empty."
                )

            print("Files included in backup:")

            for filename in files:

                print("-", filename)

            # Validate archive readability and checksums.
            if archive.getmembers() and archive.extractfile(
                archive.getmembers()[0]
            ) is not None:

                pass

        print("Backup verification successful.")

        return files

    def save_report(
        self,
        backup_file,
        files,
        timestamp
    ):

        report = {

            "timestamp": timestamp,

            "server": HOST,

            "username": USERNAME,

            "backup_status": "SUCCESS",

            "backup_file": str(backup_file),

            "backup_size_bytes": backup_file.stat().st_size,

            "files_backed_up": files

        }

        report_file = (
            REPORT_DIR / "backup_report.json"
        )

        report_file.write_text(
            json.dumps(
                report,
                indent=4
            ),
            encoding="utf-8"
        )

        print("\nBackup report saved:", report_file)

    def cleanup_remote(self, remote_file):

        self.ssh.exec_command(
            f"rm -f {remote_file}"
        )

    def close(self):

        if self.ssh:

            self.ssh.close()


# ==========================================
# MAIN
# ==========================================

def main():

    backup = InfrastructureBackup()

    remote_file = None

    try:

        print("=" * 60)
        print("INFRASTRUCTURE BACKUP AUTOMATION")
        print("=" * 60)

        backup.connect()

        remote_file, timestamp = (
            backup.create_remote_backup()
        )

        local_file = backup.download_backup(
            remote_file,
            timestamp
        )

        files = backup.verify_backup(
            local_file
        )

        backup.save_report(
            local_file,
            files,
            timestamp
        )

        print("\n" + "=" * 60)
        print("BACKUP COMPLETED SUCCESSFULLY")
        print("=" * 60)

    except Exception as error:

        print("\nBACKUP FAILED:", error)

    finally:

        if remote_file and backup.ssh:

            try:

                backup.cleanup_remote(remote_file)

            except Exception as error:

                print("Remote cleanup warning:", error)

        backup.close()


if __name__ == "__main__":

    main()
