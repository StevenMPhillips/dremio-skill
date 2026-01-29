#!/usr/bin/env python3
#
# Copyright (C) 2017-2019 Dremio Corporation. This file is confidential and private property.
#
"""Execute DML (INSERT/UPDATE/DELETE/MERGE) queries against Dremio.

Usage:
    run_dml_sql.py <sql_text>
    
Example:
    run_dml_sql.py 'INSERT INTO "my_source"."my_table" VALUES (1, "test")'
    run_dml_sql.py 'UPDATE "my_source"."my_table" SET col1 = "new" WHERE id = 1'
    run_dml_sql.py 'DELETE FROM "my_source"."my_table" WHERE id = 1'
"""

import argparse
import json
import sys

from dremio import DremioClient, DremioError


def main():
    parser = argparse.ArgumentParser(description="Execute DML query against Dremio")
    parser.add_argument("sql", nargs="?", help="SQL DML statement")
    parser.add_argument("--file", "-f", help="Read SQL from file")
    args = parser.parse_args()
    
    if args.file:
        with open(args.file) as f:
            sql = f.read()
    elif args.sql:
        sql = args.sql
    else:
        sql = sys.stdin.read()
    
    sql = sql.strip()
    if not sql:
        print("Error: No SQL provided", file=sys.stderr)
        sys.exit(1)
    
    # Validate it's a DML operation (basic check)
    sql_upper = sql.upper().lstrip()
    if not sql_upper.startswith(("INSERT", "UPDATE", "DELETE", "MERGE")):
        print("Warning: This tool is intended for DML operations (INSERT/UPDATE/DELETE/MERGE)", file=sys.stderr)
    
    try:
        client = DremioClient()
        result = client.run_dml(sql)
        print(json.dumps(result, indent=2))
    except DremioError as e:
        print(json.dumps({"error": str(e)}), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
