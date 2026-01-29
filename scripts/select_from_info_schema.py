#!/usr/bin/env python3
#
# Copyright (C) 2017-2019 Dremio Corporation. This file is confidential and private property.
#
"""Query INFORMATION_SCHEMA tables.

Usage:
    select_from_info_schema.py <sql_text>
    
Examples:
    select_from_info_schema.py 'SELECT * FROM INFORMATION_SCHEMA.TABLES LIMIT 10'
    select_from_info_schema.py 'SELECT * FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME = "orders"'
    select_from_info_schema.py 'SELECT * FROM INFORMATION_SCHEMA.SCHEMATA'
    
Available INFORMATION_SCHEMA tables:
    - CATALOGS
    - SCHEMATA  
    - TABLES
    - VIEWS
    - COLUMNS
"""

import argparse
import json
import sys

from dremio import DremioClient, DremioError


def main():
    parser = argparse.ArgumentParser(description="Query INFORMATION_SCHEMA")
    parser.add_argument("sql", nargs="?", help="SQL query against INFORMATION_SCHEMA")
    parser.add_argument("--file", "-f", help="Read SQL from file")
    parser.add_argument("--limit", "-l", type=int, default=500, help="Max rows to return")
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
    
    try:
        client = DremioClient()
        result = client.run_sql(sql, limit=args.limit)
        print(json.dumps(result, indent=2))
    except DremioError as e:
        print(json.dumps({"error": str(e)}), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
