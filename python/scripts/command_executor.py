
import subprocess

print("INFRASTRUCTURE COMMAND EXECUTOR")
print("--------------------------------")

commands = [
    ["powershell", "-NoProfile", "-Command", "Get-Date"],
    ["powershell", "-NoProfile", "-Command", "Get-Location"],
    ["powershell", "-NoProfile", "-Command", "Get-Service | Select-Object -First 5"]
]

for command in commands:

    print("\nExecuting:", command[-1])

    try:

        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            check=True
        )

        print(result.stdout)

    except subprocess.CalledProcessError as error:

        print("Command failed:", error.stderr)

    except OSError as error:

        print("Execution error:", error)

print("Command execution completed.")
