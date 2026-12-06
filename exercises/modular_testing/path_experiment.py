import sys
import os

print(f"Current working directory: {os.getcwd()}")
print(f"Module name: {__name__}")
print(f"Package name: {__package__}")
print(f"Python executable: {sys.executable}")

print("\n--- Python Search Path ---")

for index, path in enumerate(sys.path):
    print(f"{index}: {path}")