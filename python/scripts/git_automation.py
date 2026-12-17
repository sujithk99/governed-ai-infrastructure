
import subprocess
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[2]

print("GIT AUTOMATION TOOL")
print("-------------------")

commands = [
    ["git", "--version"],
    ["git", "status"],
    ["git", "branch", "--show-current"],
    ["git", "log", "-1", "--oneline"]
]

for command in commands:

    print("\nExecuting:", " ".join(command))

    try:

        result = subprocess.run(
            command,
            cwd=PROJECT_DIR,
            capture_output=True,
            text=True,
            check=True
        )

        print(result.stdout)

    except subprocess.CalledProcessError as error:

        print("Git command failed:")
        print(error.stderr)

    except FileNotFoundError:

        print("Git executable not found.")

print("Git automation completed.")
