from pathlib import Path

report_path = Path("reports") / "execution" / "results.txt"

print(f"Path: {report_path}")
print(f"Type: {type(report_path)}")
print(f"File name: {report_path.name}")
print(f"File stem: {report_path.stem}")
print(f"File suffix: {report_path.suffix}")
print(f"Parent directory: {report_path.parent}")
print(f"Path components: {report_path.parts}")
print(f"Is absolute: {report_path.is_absolute()}")
print(f"Absolute path: {report_path.absolute()}")
print(f"Current working directory: {Path.cwd()}")
print(f"Exists: {report_path.exists()}")