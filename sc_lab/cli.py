from __future__ import annotations
from pathlib import Path
import typer
from rich.console import Console
import pandas as pd

from . import io, db
from .transform import safe_name_from_relpath

app = typer.Typer(help="SkillCorner data CLI")
console = Console()

EXTS = {".csv": io.read_csv, ".json": io.read_json, ".jsonl": io.read_jsonl, ".ndjson": io.read_jsonl, ".gz": io.read_jsonl}

@app.command()
def ingest(
    src: str = typer.Option("datasets/raw", help="Source folder (recursively scanned)"),
    db_path: str = typer.Option("data/skillcorner.duckdb", help="Target DB path"),
    engine: str = typer.Option("duckdb", help="sqlite or duckdb"),
    out_csv_dir: str = typer.Option("", help="Optional: also export CSVs to this directory"),
):
    src_p = Path(src).resolve()
    db_p = Path(db_path).resolve()
    out_csv = Path(out_csv_dir).resolve() if out_csv_dir else None
    if out_csv:
        out_csv.mkdir(parents=True, exist_ok=True)
    db_p.parent.mkdir(parents=True, exist_ok=True)

    files = io.scan_files(src_p, EXTS.keys())
    if not files:
        console.print(f"[yellow]No files found in {src_p}[/yellow]")
        raise typer.Exit(0)

    for fp in sorted(files):
        rel = fp.relative_to(src_p)
        table = safe_name_from_relpath(rel)
        try:
            reader = EXTS[fp.suffix.lower()]
            df = reader(fp).reset_index(drop=True)
            # write DB
            db.write_table(df, db_p, table, engine=engine)  # type: ignore
            # optional CSV
            if out_csv:
                csv_path = out_csv / f"{table}.csv"
                df.to_csv(csv_path, index=False)
            console.print(f"[green]OK[/green] {rel} -> {table} ({len(df):,} rows, {len(df.columns)} cols)")
        except Exception as e:
            console.print(f"[red]FAIL[/red] {rel}: {e}")

if __name__ == "__main__":
    app()
