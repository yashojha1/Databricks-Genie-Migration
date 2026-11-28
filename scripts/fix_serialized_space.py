import json
import sys

# Usage: python fix_serialized_space.py artifacts/01f0d0af54901327a2080e465519cd69_dev.json
# This will overwrite the file with the corrected version.

def clean_serialized_space(serialized_space_str):
    sspace = json.loads(serialized_space_str)
    join_specs = sspace.get("instructions", {}).get("join_specs", [])
    for join in join_specs:
        if "sql" in join:
            # Remove annotation lines and empty strings
            join["sql"] = [line for line in join["sql"] if line.strip() and not line.strip().startswith("--rt=")]
    return json.dumps(sspace, ensure_ascii=False, separators=(",", ":"))

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python fix_serialized_space.py <json_file>")
        sys.exit(1)
    path = sys.argv[1]
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    orig = data["serialized_space"]
    fixed = clean_serialized_space(orig)
    data["serialized_space"] = fixed
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"Corrected serialized_space in {path}")
