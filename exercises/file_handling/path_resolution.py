from pathlib import Path

script_path = Path(__file__).resolve()
script_directory = script_path.parent
repository_root = script_path.parents[2]

relative_path = Path("reports") / "results.txt"
anchored_path = repository_root / "reports" / "results.txt"

print(f"Working directory: {Path.cwd()}")
print(f"Script path: {script_path}")
print(f"Script directory: {script_directory}")
print(f"Repository root: {repository_root}")

print("\n--- Path comparison ---")

print(f"Relative path: {relative_path}")
print(f"Resolved relative path: {relative_path.resolve()}")
print(f"Anchored path: {anchored_path}")

print("\n--- Parent hierarchy ---")

for index, parent in enumerate(script_path.parents):
    print(f"Parent {index}: {parent}")