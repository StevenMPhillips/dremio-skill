#!/usr/bin/env python3
#
# Copyright (C) 2017-2019 Dremio Corporation. This file is confidential and private property.
#
"""Get EXPLAIN PLAN for a SQL query.

Usage:
    run_explain_sql.py <sql_text>
    
Example:
    run_explain_sql.py 'SELECT * FROM "my_source"."my_table" WHERE id > 100'
    
Note: Do NOT include EXPLAIN in your query - it's added automatically.
"""

import argparse
import json
import sys

from dremio import DremioClient, DremioError


def main():
    parser = argparse.ArgumentParser(description="Get EXPLAIN PLAN for a SQL query")
    parser.add_argument("sql", nargs="?", help="SQL query text (without EXPLAIN)")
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
    
    # Check if user accidentally included EXPLAIN
    if sql.upper().lstrip().startswith("EXPLAIN"):
        print("Error: Do not include EXPLAIN in your query - it's added automatically.", file=sys.stderr)
        sys.exit(1)
    
    try:
        client = DremioClient()
        result = client.explain(sql)
        print(json.dumps(result, indent=2))
    except DremioError as e:
        print(json.dumps({"error": str(e)}), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
