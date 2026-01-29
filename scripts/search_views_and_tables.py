#!/usr/bin/env python3
#
# Copyright (C) 2017-2019 Dremio Corporation. This file is confidential and private property.
#
"""Semantic search for tables and views in Dremio.

Usage:
    search_views_and_tables.py <query>
    
Examples:
    search_views_and_tables.py "customer orders"
    search_views_and_tables.py "sales revenue by region"
    search_views_and_tables.py --max-results 20 "user activity"
"""

import argparse
import json
import sys

from dremio import DremioClient, DremioError


def main():
    parser = argparse.ArgumentParser(description="Search for tables and views in Dremio")
    parser.add_argument("query", help="Search query (natural language)")
    parser.add_argument("--max-results", "-n", type=int, default=10, help="Maximum results to return")
    args = parser.parse_args()
    
    try:
        client = DremioClient()
        result = client.search(args.query, args.max_results)
        print(json.dumps(result, indent=2))
    except DremioError as e:
        print(json.dumps({"error": str(e)}), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
