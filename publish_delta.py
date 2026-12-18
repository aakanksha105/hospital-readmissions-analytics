"""Publish the local PySpark outputs as two versioned Delta Lake tables.

From the repository root after running readmissions_etl.py:
    python -m pip install deltalake==1.7.0 pyarrow==26.0.1
    python publish_delta.py

Optional arguments: source Parquet directory and destination Delta directory.
Each rerun replaces the current snapshot in its own Delta transaction per table.
The two table commits are independent. Intended for this small local CMS extract.
"""
from pathlib import Path
import sys

import pyarrow as pa
import pyarrow.parquet as pq
from deltalake import DeltaTable, write_deltalake

PERIOD = {"state": pa.string(), "measure_id": pa.string(),
          "period_start": pa.date32(), "period_end": pa.date32()}
SCHEMAS = {
    "clean": pa.schema({"facility_id": pa.string(), "facility_name": pa.string(),
                        **PERIOD, "score": pa.float64(), "cases": pa.int64(),
                        "cms_comparison": pa.string()}),
    "state_summary": pa.schema({**PERIOD, "hospitals_listed": pa.int64(),
                                "hospitals_scored": pa.int64(),
                                "mean_hospital_score": pa.float64(),
                                "coverage_pct": pa.float64()}),
}


def publish(source="results/spark", destination="results/delta"):
    batches = {}
    for name, schema in SCHEMAS.items():
        path = Path(destination) / name
        parts = sorted((Path(source) / name).glob("part-*.parquet"))
        if not parts or any([(f.name, f.type) for f in pq.read_schema(p)] != list(zip(schema.names, schema.types)) for p in parts):
            raise ValueError(f"Missing files or unexpected schema for {name}")
        table = pq.read_table(parts).replace_schema_metadata(None)
        if not table.num_rows:
            raise ValueError(f"Empty input for {name}")
        if path.exists() and not DeltaTable.is_deltatable(str(path)):
            raise ValueError(f"Expected a Delta table at {path}")
        batches[str(path)] = table

    for path, table in batches.items():
        write_deltalake(path, table, mode="overwrite")
        snapshot = DeltaTable(path)
        if snapshot.count() != table.num_rows:
            raise RuntimeError(f"Row count mismatch for {path}")
        print(path, "version", snapshot.version(), "rows", table.num_rows)


if __name__ == "__main__":
    publish(*sys.argv[1:])
