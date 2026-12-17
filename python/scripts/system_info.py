
import platform
import os
from datetime import datetime

print("Infrastructure System Information")
print("--------------------------------")

print(f"Operating System: {platform.system()}")
print(f"OS Version: {platform.version()}")
print(f"Machine: {platform.machine()}")
print(f"Processor: {platform.processor()}")
print(f"Python Version: {platform.python_version()}")
print(f"Current User: {os.getlogin()}")
print(f"Execution Time: {datetime.now()}")
