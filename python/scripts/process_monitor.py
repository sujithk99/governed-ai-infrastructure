
import psutil

print("RUNNING PROCESS MONITOR")
print("-----------------------")

count = 0

for process in psutil.process_iter(
    ["pid", "name", "status"]
):

    try:

        print(
            "PID:", process.info["pid"],
            "| Name:", process.info["name"],
            "| Status:", process.info["status"]
        )

        count += 1

        if count == 15:
            break

    except (psutil.NoSuchProcess, psutil.AccessDenied):
        continue

print("-----------------------")
print("Processes displayed:", count)
