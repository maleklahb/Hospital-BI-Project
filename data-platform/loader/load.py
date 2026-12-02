"""Load a full CSV snapshot into DuckDB, preserving CCN leading zeroes."""
import argparse
import os
from pathlib import Path

import duckdb


def load(source: Path, database: str) -> None:
    with duckdb.connect(database) as connection:
        connection.execute("begin transaction")
        connection.execute("create schema if not exists raw")
        connection.execute(
            """
            create or replace table raw.hospital_finance as
            select trim("CCN#") as ccn,
                   cast("Year" as integer) as reporting_year,
                   cast("Net Patient Revenue" as decimal(20, 2)) as net_patient_revenue,
                   cast("Operating Expenses" as decimal(20, 2)) as operating_expenses,
                   cast("Net Income (Loss)" as decimal(20, 2)) as net_income
            from read_csv(?, header = true, all_varchar = true)
            """,
            [str(source)],
        )
        connection.execute("commit")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--database", default=os.environ.get("HOSPITAL_DB", "hospital.duckdb"))
    args = parser.parse_args()
    load(args.source, args.database)
