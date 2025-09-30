import os
import json
import zipfile
import base64
from pathlib import Path

# =====================
# Option 1: Folder <-> JSON
# =====================

def folder_to_json(folder_path):
    """Traverse folder and return JSON structure of files and subfolders."""
    def traverse(path):
        if path.is_dir():
            return {
                "type": "folder",
                "name": path.name,
                "children": [traverse(child) for child in path.iterdir()]
            }
        else:
            return {
                "type": "file",
                "name": path.name,
                "content": path.read_text(errors="ignore")  # text only
            }
    return traverse(Path(folder_path))


def json_to_folder(json_obj, out_dir):
    """Reconstruct folder structure from JSON object."""
    def build(node, base_path):
        if node["type"] == "folder":
            folder_path = base_path / node["name"]
            folder_path.mkdir(parents=True, exist_ok=True)
            for child in node.get("children", []):
                build(child, folder_path)
        elif node["type"] == "file":
            file_path = base_path / node["name"]
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(node.get("content", ""))

    build(json_obj, Path(out_dir))


# =====================
# Option 2: Folder <-> ZIP(JSON)
# =====================

def folder_to_zip_json(folder_path):
    """Zip a folder, then encode as Base64 JSON."""
    folder_path = Path(folder_path)
    zip_path = folder_path.with_suffix(".zip")

    # create zip
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, _, files in os.walk(folder_path):
            for file in files:
                abs_file = Path(root) / file
                rel_path = abs_file.relative_to(folder_path)
                zf.write(abs_file, rel_path)

    # encode zip to base64
    with open(zip_path, "rb") as f:
        encoded = base64.b64encode(f.read()).decode("utf-8")

    return {"zip_base64": encoded}


def json_to_zip(json_obj, out_zip_path):
    """Rebuild ZIP from Base64 JSON and extract."""
    data = base64.b64decode(json_obj["zip_base64"])
    with open(out_zip_path, "wb") as f:
        f.write(data)

    # extract zip
    with zipfile.ZipFile(out_zip_path, "r") as zf:
        zf.extractall(Path(out_zip_path).with_suffix(""))


# =====================
# Example Usage
# =====================

if __name__ == "__main__":
    folder_starting_root = "./sample_data"

    # --- Option 1: Folder <-> JSON ---
    json_repr = folder_to_json(folder_starting_root)
    with open("folder.json", "w") as f:
        json.dump(json_repr, f, indent=2)

    json_to_folder(json_repr, "reconstructed_from_json")

    # --- Option 2: Folder <-> ZIP(JSON) ---
    zip_json = folder_to_zip_json(folder_starting_root)
    with open("folder_zip.json", "w") as f:
        json.dump(zip_json, f)

    json_to_zip(zip_json, "reconstructed.zip")

