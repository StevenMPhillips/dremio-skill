#!/usr/bin/env python3
#
# Copyright (C) 2017-2019 Dremio Corporation. This file is confidential and private property.
#
"""Get recent job history summary.

Usage:
    get_recent_jobs_summary.py [--hours N] [--limit N]
    
Examples:
    get_recent_jobs_summary.py                  # Last 24 hours, up to 100 jobs
    get_recent_jobs_summary.py --hours 1        # Last hour
    get_recent_jobs_summary.py --limit 10       # Only 10 most recent
    get_recent_jobs_summary.py --user admin     # Jobs by specific user
"""

import argparse
import json
import sys

from dremio import DremioClient, DremioError


def main():
    parser = argparse.ArgumentParser(description="Get recent jobs summary")
    parser.add_argument("--hours", "-t", type=int, default=24, help="Hours to look back (default: 24)")
    parser.add_argument("--limit", "-l", type=int, default=100, help="Maximum jobs to retrieve (default: 100)")
    parser.add_argument("--user", "-u", help="Filter by user")
    args = parser.parse_args()
    
    try:
        client = DremioClient()
        result = client.get_jobs(hours=args.hours, limit=args.limit, user=args.user)
        print(json.dumps(result, indent=2))
    except DremioError as e:
        print(json.dumps({"error": str(e)}), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
