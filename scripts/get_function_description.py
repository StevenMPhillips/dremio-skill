#!/usr/bin/env python3
#
# Copyright (C) 2017-2019 Dremio Corporation. This file is confidential and private property.
#
"""Get documentation for SQL functions.

Usage:
    get_function_description.py <function_name>
    get_function_description.py --list
    
Examples:
    get_function_description.py SUBSTRING
    get_function_description.py DATE_TRUNC
    get_function_description.py --list  # List all functions
"""

import argparse
import json
import sys

from dremio import DremioClient, DremioError


def main():
    parser = argparse.ArgumentParser(description="Get SQL function documentation")
    parser.add_argument("name", nargs="?", help="Function name")
    parser.add_argument("--list", "-l", action="store_true", help="List all functions")
    args = parser.parse_args()
    
    try:
        client = DremioClient()
        
        if args.list:
            result = client.list_functions()
        elif args.name:
            result = client.get_function(args.name)
        else:
            parser.print_help()
            sys.exit(1)
        
        print(json.dumps(result, indent=2))
    except DremioError as e:
        print(json.dumps({"error": str(e)}), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
