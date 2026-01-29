#!/usr/bin/env python3
#
# Copyright (C) 2017-2019 Dremio Corporation. This file is confidential and private property.
#
"""Get data lineage for a table or view.

Usage:
    get_lineage.py <path_component> [<path_component> ...]
    
Examples:
    get_lineage.py "my_source" "my_schema" "my_view"
    get_lineage.py Sales "Revenue Report"
    
Output shows:
    - Upstream dependencies (what this view/table depends on)
    - Downstream dependents (what depends on this view/table)
"""

import argparse
import json
import sys

from dremio import DremioClient, DremioError


def main():
    parser = argparse.ArgumentParser(
        description="Get data lineage for a table or view",
        epilog="Path components should be provided as separate arguments",
    )
    parser.add_argument("path", nargs="+", help="Path components (e.g., source schema table)")
    args = parser.parse_args()
    
    try:
        client = DremioClient()
        result = client.get_lineage(*args.path)
        print(json.dumps(result, indent=2))
    except DremioError as e:
        print(json.dumps({"error": str(e)}), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
