#!/usr/bin/env python3
#
# Copyright (C) 2017-2019 Dremio Corporation. This file is confidential and private property.
#
"""Analyze query performance profile.

Usage:
    analyze_query_profile.py <job_id>
    
Examples:
    analyze_query_profile.py 1a2b3c4d-5e6f-7890-abcd-ef1234567890
    
Output includes:
    - Query plan phases and operators
    - Time spent in each phase
    - Data volumes processed
    - Potential bottlenecks
"""

import argparse
import json
import sys

from dremio import DremioClient, DremioError


def main():
    parser = argparse.ArgumentParser(description="Analyze query performance profile")
    parser.add_argument("job_id", help="Job ID to analyze")
    args = parser.parse_args()
    
    try:
        client = DremioClient()
        result = client.analyze_profile(args.job_id)
        print(json.dumps(result, indent=2))
    except DremioError as e:
        print(json.dumps({"error": str(e)}), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
