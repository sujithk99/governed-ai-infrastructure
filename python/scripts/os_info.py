
import os
import platform

print("OPERATING SYSTEM INFORMATION")
print("-----------------------------")

print("OS Name:", os.name)
print("System:", platform.system())
print("Release:", platform.release())
print("Version:", platform.version())
print("Machine:", platform.machine())
print("Processor:", platform.processor())

print("Current Directory:", os.getcwd())
print("Current User:", os.getenv("USERNAME"))
print("Home Directory:", os.getenv("USERPROFILE"))
