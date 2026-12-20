
import paramiko

print("=" * 45)
print("INFRASTRUCTURE SSH AUTOMATION")
print("=" * 45)

# SSH client initialization
ssh = paramiko.SSHClient()

# Trust only hosts whose SSH fingerprints
# have been independently verified.
ssh.load_system_host_keys()

print("\nSSH client initialized successfully.")

print("Paramiko version:", paramiko.__version__)

print("\nSSH automation environment ready.")
