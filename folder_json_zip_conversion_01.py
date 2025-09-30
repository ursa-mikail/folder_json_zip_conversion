import os
import json
import base64
from pathlib import Path


# =====================
# Option 1: Folder <-> JSON (text + binary safe)
# =====================

def folder_to_json(folder_path):
    """Traverse folder and return JSON structure of files/folders with text or base64 content."""
    def traverse(path):
        if path.is_dir():
            return {
                "type": "folder",
                "name": path.name,
                "children": [traverse(child) for child in path.iterdir()]
            }
        else:
            # Try reading as UTF-8 text
            try:
                content = path.read_text(encoding="utf-8")
                return {
                    "type": "file",
                    "name": path.name,
                    "encoding": "utf-8",
                    "content": content
                }
            except UnicodeDecodeError:
                # Fallback: binary file → base64
                with open(path, "rb") as f:
                    b64content = base64.b64encode(f.read()).decode("utf-8")
                return {
                    "type": "file",
                    "name": path.name,
                    "encoding": "base64",
                    "content": b64content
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
            if node.get("encoding") == "utf-8":
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(node.get("content", ""))
            elif node.get("encoding") == "base64":
                data = base64.b64decode(node.get("content", ""))
                with open(file_path, "wb") as f:
                    f.write(data)

    build(json_obj, Path(out_dir))


# =====================
# Example Usage
# =====================
if __name__ == "__main__":
    folder_starting_root = "./sample_data"

    # Encode folder into JSON
    json_repr = folder_to_json(folder_starting_root)
    with open("folder.json", "w", encoding="utf-8") as f:
        json.dump(json_repr, f, indent=2)

    # Decode JSON back into folder
    json_to_folder(json_repr, "reconstructed_from_json")

"""
Each file node has an "encoding" field: either "utf-8" or "base64".

Text files are stored as raw text.

Binary files (images, PDFs, executables, etc.) are stored safely as base64.

Round-tripping preserves both text and binary content.
"""
