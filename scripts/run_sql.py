#!/usr/bin/env python3
#
# Copyright (C) 2017-2019 Dremio Corporation. This file is confidential and private property.
#
"""Execute SELECT queries against Dremio.

Usage:
    run_sql.py <sql_text>
    run_sql.py --file <sql_file>
    
Example:
    run_sql.py 'SELECT * FROM "my_source"."my_table" LIMIT 10'
"""

import argparse
import json
import sys

from dremio import DremioClient, DremioError


def main():
    parser = argparse.ArgumentParser(description="Execute SELECT query against Dremio")
    parser.add_argument("sql", nargs="?", help="SQL query text")
    parser.add_argument("--file", "-f", help="Read SQL from file")
    parser.add_argument("--limit", "-l", type=int, default=500, help="Max rows to return (default: 500)")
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
    
    # Validate it's a SELECT (basic check)
    sql_upper = sql.upper().lstrip()
    if sql_upper.startswith(("INSERT", "UPDATE", "DELETE", "MERGE", "DROP", "CREATE", "ALTER", "TRUNCATE")):
        print("Error: This tool is for SELECT queries only. Use run_dml_sql.py for DML operations.", file=sys.stderr)
        sys.exit(1)
    
    try:
        client = DremioClient()
        result = client.run_sql(sql, limit=args.limit)
        print(json.dumps(result, indent=2))
    except DremioError as e:
        print(json.dumps({"error": str(e)}), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
