
import psutil

print("DISK SPACE MONITOR")
print("------------------")

disk = psutil.disk_usage("C:\\")

total = disk.total / (1024**3)
used = disk.used / (1024**3)
free = disk.free / (1024**3)

print("Total Disk:", round(total, 2), "GB")
print("Used Disk:", round(used, 2), "GB")
print("Free Disk:", round(free, 2), "GB")
print("Disk Usage:", disk.percent, "%")

if disk.percent >= 90:
    print("ALERT: Critical disk usage!")

elif disk.percent >= 75:
    print("WARNING: Disk usage is high.")

else:
    print("STATUS: Disk space is normal.")
