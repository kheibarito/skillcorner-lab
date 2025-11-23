from __future__ import annotations
from pathlib import Path
import json, gzip
import pandas as pd
from typing import Iterable

def _open_text(path: Path):
    # auto-detect gzip by magic bytes
    with path.open("rb") as fb:
        head = fb.read(2)
    if head == b"\x1f\x8b" or path.suffix.lower() == ".gz":
        return gzip.open(path, "rt", encoding="utf-8-sig")
    return path.open("r", encoding="utf-8-sig")

def read_csv(path: Path) -> pd.DataFrame:
    return pd.read_csv(path)

def read_json(path: Path) -> pd.DataFrame:
    with _open_text(path) as f:
        data = json.load(f)
    if isinstance(data, list):
        if data and not isinstance(data[0], (dict, list)):
            return pd.DataFrame({"value": data})
        return pd.json_normalize(data, max_level=1)
    elif isinstance(data, dict):
        return pd.json_normalize(data, max_level=1)
    return pd.DataFrame({"value": [data]})

def read_jsonl(path: Path) -> pd.DataFrame:
    with _open_text(path) as f:
        text = f.read()
    # JSON array masquerading as jsonl
    first = next((c for c in text if not c.isspace()), "")
    if first == "[":
        data = json.loads(text)
        if isinstance(data, list):
            if data and not isinstance(data[0], dict):
                return pd.DataFrame({"value": data})
            return pd.json_normalize(data, max_level=1)
        return pd.DataFrame({"value": [data]})

    records = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line in {",", "[", "]"}:
            continue
        obj = json.loads(line.lstrip("\ufeff"))
        records.append(obj)
    if not records:
        return pd.DataFrame()
    if not isinstance(records[0], dict):
        return pd.DataFrame({"value": records})
    return pd.json_normalize(records, max_level=1)

def scan_files(root: Path, exts: Iterable[str]) -> list[Path]:
    return [p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in exts]
