#!/usr/bin/env python3
#
# Copyright (C) 2017-2019 Dremio Corporation. This file is confidential and private property.
#
"""Test Dremio connection and validate configuration.

Usage:
    test_connection.py
    test_connection.py --verbose
    
Example:
    export DREMIO_URL="https://dremio.example.com"
    export DREMIO_PAT="your-personal-access-token"
    ./test_connection.py
    
Returns:
    Exit code 0 on success, 1 on failure.
"""

import argparse
import json
import os
import sys
import urllib.request
import urllib.error
from typing import Optional


def check_env_vars() -> tuple[bool, str, Optional[str], Optional[str]]:
    """Check if required environment variables are set.
    
    Returns:
        (success, message, url, pat)
    """
    url = os.environ.get("DREMIO_URL")
    pat = os.environ.get("DREMIO_PAT")
    
    issues = []
    if not url:
        issues.append("DREMIO_URL is not set")
    elif not url.startswith(("http://", "https://")):
        issues.append(f"DREMIO_URL must start with http:// or https:// (got: {url[:50]})")
    
    if not pat:
        issues.append("DREMIO_PAT is not set")
    elif len(pat) < 10:
        issues.append("DREMIO_PAT looks too short to be a valid token")
    
    if issues:
        return False, "; ".join(issues), url, pat
    
    return True, "Environment variables OK", url.rstrip("/"), pat


def test_api_connection(url: str, pat: str, verbose: bool = False) -> tuple[bool, str, dict]:
    """Test API connectivity by fetching user info.
    
    Returns:
        (success, message, details)
    """
    endpoint = f"{url}/api/v3/user"
    headers = {
        "Authorization": f"Bearer {pat}",
        "Accept": "application/json",
    }
    
    req = urllib.request.Request(endpoint, headers=headers, method="GET")
    
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode())
            user_name = data.get("userName", data.get("name", "unknown"))
            return True, f"Connected as: {user_name}", data
    except urllib.error.HTTPError as e:
        error_body = e.read().decode() if e.fp else ""
        if e.code == 401:
            return False, "Authentication failed - check DREMIO_PAT", {"error": error_body, "status": e.code}
        elif e.code == 403:
            return False, "Access forbidden - token may lack permissions", {"error": error_body, "status": e.code}
        elif e.code == 404:
            # Try alternate endpoint for older Dremio versions
            return test_alternate_endpoint(url, pat, verbose)
        else:
            return False, f"HTTP error {e.code}: {e.reason}", {"error": error_body, "status": e.code}
    except urllib.error.URLError as e:
        return False, f"Connection failed: {e.reason}", {"error": str(e.reason)}
    except Exception as e:
        return False, f"Unexpected error: {str(e)}", {"error": str(e)}


def test_alternate_endpoint(url: str, pat: str, verbose: bool = False) -> tuple[bool, str, dict]:
    """Try alternate endpoint for connectivity test."""
    endpoint = f"{url}/api/v3/catalog"
    headers = {
        "Authorization": f"Bearer {pat}",
        "Accept": "application/json",
    }
    
    req = urllib.request.Request(endpoint, headers=headers, method="GET")
    
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode())
            return True, "Connected (catalog endpoint)", {"catalog_items": len(data.get("data", []))}
    except urllib.error.HTTPError as e:
        error_body = e.read().decode() if e.fp else ""
        return False, f"HTTP error {e.code}: {e.reason}", {"error": error_body, "status": e.code}
    except Exception as e:
        return False, f"Connection failed: {str(e)}", {"error": str(e)}


def test_simple_query(url: str, pat: str, verbose: bool = False) -> tuple[bool, str, dict]:
    """Test running a simple SQL query."""
    endpoint = f"{url}/api/v3/sql"
    headers = {
        "Authorization": f"Bearer {pat}",
        "Content-Type": "application/json",
        "Accept": "application/json",
    }
    
    data = json.dumps({"sql": "SELECT 1 AS test_value"}).encode()
    req = urllib.request.Request(endpoint, data=data, headers=headers, method="POST")
    
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            result = json.loads(resp.read().decode())
            job_id = result.get("id")
            if job_id:
                return True, f"Query submitted (job: {job_id})", result
            else:
                return False, "No job ID returned", result
    except urllib.error.HTTPError as e:
        error_body = e.read().decode() if e.fp else ""
        return False, f"Query failed: HTTP {e.code}", {"error": error_body, "status": e.code}
    except Exception as e:
        return False, f"Query error: {str(e)}", {"error": str(e)}


def main():
    parser = argparse.ArgumentParser(description="Test Dremio connection")
    parser.add_argument("--verbose", "-v", action="store_true", help="Show detailed output")
    parser.add_argument("--json", "-j", action="store_true", help="Output as JSON")
    args = parser.parse_args()
    
    results = {
        "success": False,
        "checks": [],
    }
    all_passed = True
    
    # Check 1: Environment variables
    env_ok, env_msg, url, pat = check_env_vars()
    results["checks"].append({
        "name": "Environment Variables",
        "passed": env_ok,
        "message": env_msg,
    })
    if not env_ok:
        all_passed = False
    
    # Check 2: API connection (only if env vars OK)
    if env_ok:
        api_ok, api_msg, api_details = test_api_connection(url, pat, args.verbose)
        check_result = {
            "name": "API Connection",
            "passed": api_ok,
            "message": api_msg,
        }
        if args.verbose:
            check_result["details"] = api_details
        results["checks"].append(check_result)
        if not api_ok:
            all_passed = False
    
    # Check 3: SQL query (only if API connection OK)
    if env_ok and api_ok:
        query_ok, query_msg, query_details = test_simple_query(url, pat, args.verbose)
        check_result = {
            "name": "SQL Execution",
            "passed": query_ok,
            "message": query_msg,
        }
        if args.verbose:
            check_result["details"] = query_details
        results["checks"].append(check_result)
        if not query_ok:
            all_passed = False
    
    results["success"] = all_passed
    
    # Output
    if args.json:
        print(json.dumps(results, indent=2))
    else:
        print("=" * 50)
        print("Dremio Connection Test")
        print("=" * 50)
        for check in results["checks"]:
            status = "✓" if check["passed"] else "✗"
            print(f"{status} {check['name']}: {check['message']}")
            if args.verbose and "details" in check:
                print(f"  Details: {json.dumps(check['details'], indent=4)}")
        print("=" * 50)
        if all_passed:
            print("All checks passed!")
        else:
            print("Some checks failed. See above for details.")
    
    sys.exit(0 if all_passed else 1)


if __name__ == "__main__":
    main()
