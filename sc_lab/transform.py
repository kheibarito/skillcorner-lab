import re
from pathlib import Path

def safe_name_from_relpath(relpath: Path) -> str:
    name = re.sub(r"[\\/]+", "__", str(relpath.with_suffix("")))
    name = re.sub(r"[^0-9A-Za-z_]+", "_", name)
    name = re.sub(r"__+", "__", name).strip("_")
    if name and name[0].isdigit():
        name = f"t_{name}"
    return name or "table"
