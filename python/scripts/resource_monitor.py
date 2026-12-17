
import psutil
import platform

print("SYSTEM RESOURCE MONITOR")
print("-----------------------")

# CPU monitoring
cpu_usage = psutil.cpu_percent(interval=1)

print("CPU Usage:", cpu_usage, "%")

# Memory monitoring
memory = psutil.virtual_memory()

print("Total Memory:", round(memory.total / (1024**3), 2), "GB")
print("Used Memory:", round(memory.used / (1024**3), 2), "GB")
print("Available Memory:", round(memory.available / (1024**3), 2), "GB")
print("Memory Usage:", memory.percent, "%")

# Operating system
print("Operating System:", platform.system())
