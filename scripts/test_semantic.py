from pathlib import Path
import yaml

root = Path(__file__).resolve().parents[1]

with open(root / "semantic" / "sales.yml") as file:
    semantic = yaml.safe_load(file)

print("Dimensions :")
for name in semantic["dimensions"]:
    print("-", name)

print("\nMetrics :")
for name in semantic["metrics"]:
    print("-", name)