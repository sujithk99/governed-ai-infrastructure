
import paramiko

HOST = "127.0.0.1"
PORT = 22
USERNAME = "thesusujith"

PRIVATE_KEY = r"C:\Users\thesu\.ssh\id_ed25519"

commands = [
    "whoami",
    "hostname",
    "uname -a",
    "uptime",
    "free -h",
    "df -h /"
]

print("=" * 50)
print("PYTHON SSH INFRASTRUCTURE AUTOMATION")
print("=" * 50)

ssh = paramiko.SSHClient()

# Verify the server against known host keys.
ssh.load_system_host_keys()

try:
    key = paramiko.Ed25519Key.from_private_key_file(
        PRIVATE_KEY
    )

    ssh.connect(
        hostname=HOST,
        port=PORT,
        username=USERNAME,
        pkey=key,
        timeout=10
    )

    print("\nSSH CONNECTION: SUCCESS")

    for command in commands:
        print(f"\nExecuting: {command}")
        stdin, stdout, stderr = ssh.exec_command(command)

        output = stdout.read().decode().strip()
        error = stderr.read().decode().strip()
        exit_code = stdout.channel.recv_exit_status()

        print("Exit code:", exit_code)

        if output:
            print(output)

        if error:
            print("ERROR:", error)

    print("\nSSH AUTOMATION COMPLETED")

except Exception as error:
    print("\nSSH CONNECTION FAILED")
    print("Details:", error)

finally:
    ssh.close()
