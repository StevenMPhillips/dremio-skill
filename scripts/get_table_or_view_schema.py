#!/usr/bin/env python3
#
# Copyright (C) 2017-2019 Dremio Corporation. This file is confidential and private property.
#
"""Get column definitions for a table or view.

Usage:
    get_table_or_view_schema.py <path_component> [<path_component> ...]
    
Examples:
    get_table_or_view_schema.py "my_source" "my_schema" "my_table"
    get_table_or_view_schema.py Sales Orders
    get_table_or_view_schema.py "@user" "my_view"
"""

import argparse
import json
import sys

from dremio import DremioClient, DremioError


def main():
    parser = argparse.ArgumentParser(
        description="Get schema for a table or view",
        epilog="Path components should be provided as separate arguments",
    )
    parser.add_argument("path", nargs="+", help="Path components (e.g., source schema table)")
    args = parser.parse_args()
    
    try:
        client = DremioClient()
        result = client.get_schema(*args.path)
        print(json.dumps(result, indent=2))
    except DremioError as e:
        print(json.dumps({"error": str(e)}), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
