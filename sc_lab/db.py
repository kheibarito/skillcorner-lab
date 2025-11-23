from __future__ import annotations
from pathlib import Path
import sqlite3
import duckdb
import pandas as pd
from typing import Literal

Engine = Literal["sqlite", "duckdb"]

def write_table(df: pd.DataFrame, db_path: Path, table: str, engine: Engine):
    if engine == "sqlite":
        con = sqlite3.connect(db_path)
        try:
            df.to_sql(table, con, if_exists="replace", index=False)
        finally:
            con.close()
    elif engine == "duckdb":
        con = duckdb.connect(db_path.as_posix())
        try:
            con.register("df", df)
            con.execute(f'CREATE TABLE IF NOT EXISTS "{table}" AS SELECT * FROM df').fetchdf()
            # replace behavior
            con.execute(f'DROP TABLE "{table}"')
            con.register("df2", df)
            con.execute(f'CREATE TABLE "{table}" AS SELECT * FROM df2')
        finally:
            con.close()
    else:
        raise ValueError("engine must be 'sqlite' or 'duckdb'")
