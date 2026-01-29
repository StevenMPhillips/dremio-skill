#!/usr/bin/env python3
#
# Copyright (C) 2017-2019 Dremio Corporation. This file is confidential and private property.
#
"""
Dremio REST API Python Client Library.

A comprehensive, Pythonic wrapper for the Dremio REST API with PAT authentication.

Usage as library:
    from dremio import DremioClient, DremioError
    
    client = DremioClient()  # Uses DREMIO_URL and DREMIO_PAT env vars
    # or
    client = DremioClient(url="https://dremio.example.com", pat="your-pat-token")
    
    # Run a query
    result = client.run_sql("SELECT * FROM my_table LIMIT 10")
    
    # Search for datasets
    datasets = client.search("customer orders")
    
    # Get schema
    schema = client.get_schema("my_source", "my_schema", "my_table")

Environment variables:
    DREMIO_URL  - Base URL of Dremio instance (e.g., https://dremio.example.com)
    DREMIO_PAT  - Personal Access Token for authentication
"""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any, Optional
from urllib.parse import quote, urljoin


# =============================================================================
# Exceptions
# =============================================================================

class DremioError(Exception):
    """Base exception for Dremio client errors."""
    pass


class DremioConnectionError(DremioError):
    """Raised when connection to Dremio fails."""
    pass


class DremioAuthError(DremioError):
    """Raised when authentication fails."""
    pass


class DremioConfigError(DremioError):
    """Raised when configuration is missing or invalid."""
    pass


class DremioQueryError(DremioError):
    """Raised when a query fails."""
    
    def __init__(self, message: str, job_id: str = None, sql: str = None):
        super().__init__(message)
        self.job_id = job_id
        self.sql = sql


class DremioTimeoutError(DremioError):
    """Raised when an operation times out."""
    
    def __init__(self, message: str, job_id: str = None):
        super().__init__(message)
        self.job_id = job_id


class DremioNotFoundError(DremioError):
    """Raised when a requested resource is not found."""
    pass


# =============================================================================
# Data Classes
# =============================================================================

@dataclass
class Column:
    """Represents a column in a dataset schema."""
    name: str
    type: str
    type_info: dict
    
    @classmethod
    def from_api(cls, data: dict) -> Column:
        return cls(
            name=data.get("name", ""),
            type=data.get("type", {}).get("name", "UNKNOWN"),
            type_info=data.get("type", {}),
        )


@dataclass
class JobInfo:
    """Summary information about a Dremio job."""
    id: str
    state: str
    query_type: str
    user: str
    start_time: int
    end_time: Optional[int]
    duration: Optional[int]
    row_count: Optional[int]
    description: str
    
    @classmethod
    def from_api(cls, data: dict) -> JobInfo:
        return cls(
            id=data.get("id", ""),
            state=data.get("state", data.get("jobState", "UNKNOWN")),
            query_type=data.get("queryType", "UNKNOWN"),
            user=data.get("user", ""),
            start_time=data.get("startTime", 0),
            end_time=data.get("endTime"),
            duration=data.get("duration"),
            row_count=data.get("outputRecords"),
            description=data.get("description", "")[:100],
        )


# =============================================================================
# Function Documentation
# =============================================================================

FUNCTION_DOCS = {
    # String functions
    "CONCAT": {"syntax": "CONCAT(str1, str2, ...)", "description": "Concatenate strings"},
    "SUBSTRING": {"syntax": "SUBSTRING(str, start [, length])", "description": "Extract substring"},
    "UPPER": {"syntax": "UPPER(str)", "description": "Convert to uppercase"},
    "LOWER": {"syntax": "LOWER(str)", "description": "Convert to lowercase"},
    "TRIM": {"syntax": "TRIM([BOTH|LEADING|TRAILING] [chars] FROM str)", "description": "Remove characters"},
    "LENGTH": {"syntax": "LENGTH(str)", "description": "String length in characters"},
    "REPLACE": {"syntax": "REPLACE(str, from, to)", "description": "Replace occurrences"},
    "REGEXP_LIKE": {"syntax": "REGEXP_LIKE(str, pattern)", "description": "Regex pattern match"},
    "REGEXP_REPLACE": {"syntax": "REGEXP_REPLACE(str, pattern, replacement)", "description": "Regex replace"},
    
    # Date/Time functions
    "DATE_TRUNC": {"syntax": "DATE_TRUNC(unit, timestamp)", "description": "Truncate to specified precision (YEAR, MONTH, DAY, HOUR, MINUTE, SECOND)"},
    "DATE_ADD": {"syntax": "DATE_ADD(date, interval)", "description": "Add interval to date"},
    "DATE_SUB": {"syntax": "DATE_SUB(date, interval)", "description": "Subtract interval from date"},
    "EXTRACT": {"syntax": "EXTRACT(field FROM date)", "description": "Extract date/time field"},
    "CURRENT_DATE": {"syntax": "CURRENT_DATE", "description": "Current date"},
    "CURRENT_TIMESTAMP": {"syntax": "CURRENT_TIMESTAMP", "description": "Current timestamp"},
    "TO_DATE": {"syntax": "TO_DATE(str, format)", "description": "Parse string to date"},
    "TO_TIMESTAMP": {"syntax": "TO_TIMESTAMP(str, format)", "description": "Parse string to timestamp"},
    
    # Aggregate functions
    "COUNT": {"syntax": "COUNT(*) or COUNT(expr)", "description": "Count rows"},
    "SUM": {"syntax": "SUM(expr)", "description": "Sum values"},
    "AVG": {"syntax": "AVG(expr)", "description": "Average value"},
    "MIN": {"syntax": "MIN(expr)", "description": "Minimum value"},
    "MAX": {"syntax": "MAX(expr)", "description": "Maximum value"},
    "STDDEV": {"syntax": "STDDEV(expr)", "description": "Standard deviation"},
    "VARIANCE": {"syntax": "VARIANCE(expr)", "description": "Variance"},
    "LISTAGG": {"syntax": "LISTAGG(expr [, delimiter]) WITHIN GROUP (ORDER BY ...)", "description": "Concatenate values"},
    
    # Window functions
    "ROW_NUMBER": {"syntax": "ROW_NUMBER() OVER (...)", "description": "Sequential row number"},
    "RANK": {"syntax": "RANK() OVER (...)", "description": "Rank with gaps"},
    "DENSE_RANK": {"syntax": "DENSE_RANK() OVER (...)", "description": "Rank without gaps"},
    "LAG": {"syntax": "LAG(expr [, offset [, default]]) OVER (...)", "description": "Previous row value"},
    "LEAD": {"syntax": "LEAD(expr [, offset [, default]]) OVER (...)", "description": "Next row value"},
    "FIRST_VALUE": {"syntax": "FIRST_VALUE(expr) OVER (...)", "description": "First value in window"},
    "LAST_VALUE": {"syntax": "LAST_VALUE(expr) OVER (...)", "description": "Last value in window"},
    
    # Type conversion
    "CAST": {"syntax": "CAST(expr AS type)", "description": "Convert to type"},
    "CONVERT_TO": {"syntax": "CONVERT_TO(expr, type)", "description": "Convert to binary"},
    "CONVERT_FROM": {"syntax": "CONVERT_FROM(binary, type)", "description": "Convert from binary"},
    
    # Conditional
    "CASE": {"syntax": "CASE WHEN cond THEN result [ELSE default] END", "description": "Conditional expression"},
    "COALESCE": {"syntax": "COALESCE(expr1, expr2, ...)", "description": "First non-null value"},
    "NULLIF": {"syntax": "NULLIF(expr1, expr2)", "description": "NULL if equal"},
    "NVL": {"syntax": "NVL(expr, default)", "description": "Default if null"},
    "DECODE": {"syntax": "DECODE(expr, search, result [, default])", "description": "Search and replace"},
    
    # JSON functions
    "FLATTEN": {"syntax": "FLATTEN(array_col)", "description": "Flatten array to rows"},
    "KVGEN": {"syntax": "KVGEN(map_col)", "description": "Generate key-value pairs"},
}


# =============================================================================
# DremioClient Class
# =============================================================================

class DremioClient:
    """
    Comprehensive Python client for the Dremio REST API.
    
    This client provides a clean, Pythonic interface for interacting with Dremio,
    including SQL execution, catalog discovery, lineage tracking, and job analysis.
    
    Args:
        url: Base URL of the Dremio instance (falls back to DREMIO_URL env var)
        pat: Personal Access Token (falls back to DREMIO_PAT env var)
        timeout: Default request timeout in seconds (default: 300)
    
    Raises:
        DremioConfigError: If URL or PAT is not provided and not in environment
    
    Example:
        >>> client = DremioClient()
        >>> result = client.run_sql("SELECT 1 AS test")
        >>> print(result["rows"])
        [{'test': 1}]
    """
    
    def __init__(
        self,
        url: str = None,
        pat: str = None,
        project_id: str = None,
        timeout: int = 300,
    ):
        self.url = (url or os.environ.get("DREMIO_URL", "")).rstrip("/")
        self.pat = pat or os.environ.get("DREMIO_PAT", "")
        self.project_id = project_id or os.environ.get("DREMIO_PROJECT_ID", "")
        self.timeout = timeout
        
        # Detect Dremio Cloud from URL
        self.is_cloud = "dremio.cloud" in self.url
        
        if not self.url:
            raise DremioConfigError(
                "Dremio URL not provided. Set DREMIO_URL environment variable "
                "or pass url parameter."
            )
        if not self.pat:
            raise DremioConfigError(
                "Dremio PAT not provided. Set DREMIO_PAT environment variable "
                "or pass pat parameter."
            )
        if self.is_cloud and not self.project_id:
            raise DremioConfigError(
                "Dremio Cloud requires a project ID. Set DREMIO_PROJECT_ID environment variable "
                "or pass project_id parameter."
            )
    
    def _api_path(self, endpoint: str) -> str:
        """Convert an endpoint to the appropriate API path for Cloud or self-hosted."""
        if self.is_cloud:
            # Dremio Cloud: /v0/projects/{project_id}/...
            # Map common endpoints
            if endpoint.startswith("/api/v3/"):
                cloud_endpoint = endpoint.replace("/api/v3/", "")
                return f"/v0/projects/{self.project_id}/{cloud_endpoint}"
            return endpoint
        return endpoint
    
    # =========================================================================
    # Low-level API
    # =========================================================================
    
    def api_request(
        self,
        method: str,
        endpoint: str,
        data: Optional[dict] = None,
        params: Optional[dict] = None,
        timeout: Optional[int] = None,
    ) -> dict[str, Any]:
        """
        Make an authenticated request to the Dremio REST API.
        
        Args:
            method: HTTP method (GET, POST, PUT, DELETE)
            endpoint: API endpoint path (e.g., "/api/v3/sql")
            data: Request body as dictionary (will be JSON encoded)
            params: Query string parameters
            timeout: Request timeout in seconds (overrides default)
        
        Returns:
            Parsed JSON response as dictionary
        
        Raises:
            DremioConnectionError: If connection fails
            DremioAuthError: If authentication fails (401/403)
            DremioError: For other HTTP errors
        
        Example:
            >>> response = client.api_request("GET", "/api/v3/catalog")
        """
        # Convert endpoint for Cloud API if needed
        api_endpoint = self._api_path(endpoint)
        url = urljoin(self.url + "/", api_endpoint.lstrip("/"))
        
        if params:
            query = "&".join(
                f"{k}={urllib.parse.quote(str(v))}" 
                for k, v in params.items()
            )
            url = f"{url}?{query}"
        
        headers = {
            "Authorization": f"Bearer {self.pat}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        
        body = json.dumps(data).encode() if data else None
        req = urllib.request.Request(url, data=body, headers=headers, method=method)
        
        try:
            with urllib.request.urlopen(req, timeout=timeout or self.timeout) as resp:
                return json.loads(resp.read().decode())
        except urllib.error.HTTPError as e:
            error_body = e.read().decode() if e.fp else ""
            try:
                error_json = json.loads(error_body)
                error_msg = error_json.get("errorMessage", error_body)
            except json.JSONDecodeError:
                error_msg = error_body or e.reason
            
            if e.code in (401, 403):
                raise DremioAuthError(f"Authentication failed: {error_msg}")
            elif e.code == 404:
                raise DremioNotFoundError(f"Not found: {error_msg}")
            else:
                raise DremioError(f"HTTP {e.code}: {error_msg}")
        except urllib.error.URLError as e:
            raise DremioConnectionError(f"Connection error: {e.reason}")
    
    # =========================================================================
    # SQL Execution
    # =========================================================================
    
    def _submit_sql(self, sql: str, context: Optional[list[str]] = None) -> dict:
        """Submit a SQL query and return job info."""
        payload = {"sql": sql}
        if context:
            payload["context"] = context
        return self.api_request("POST", "/api/v3/sql", data=payload)
    
    def _get_job_status(self, job_id: str) -> dict:
        """Get job status."""
        return self.api_request("GET", f"/api/v3/job/{job_id}")
    
    def _get_job_results(self, job_id: str, offset: int = 0, limit: int = 500) -> dict:
        """Get results for a completed job."""
        return self.api_request(
            "GET",
            f"/api/v3/job/{job_id}/results",
            params={"offset": offset, "limit": limit}
        )
    
    def _wait_for_job(self, job_id: str, timeout_seconds: int = None) -> dict:
        """Wait for job completion and return final status."""
        timeout = timeout_seconds or self.timeout
        start = time.time()
        
        while time.time() - start < timeout:
            status = self._get_job_status(job_id)
            job_state = status.get("jobState", "")
            
            if job_state in ("COMPLETED", "CANCELED", "FAILED"):
                return status
            
            time.sleep(0.5)
        
        raise DremioTimeoutError(
            f"Job {job_id} timed out after {timeout}s",
            job_id=job_id
        )
    
    def run_sql(
        self,
        sql: str,
        limit: int = 500,
        context: Optional[list[str]] = None,
        timeout: int = None,
    ) -> dict[str, Any]:
        """
        Execute a SELECT query and return results.
        
        Submits the SQL, waits for completion, and returns the result rows.
        
        Args:
            sql: SQL SELECT query to execute
            limit: Maximum rows to return (default: 500)
            context: Optional query context path (e.g., ["my_source", "my_schema"])
            timeout: Query timeout in seconds (overrides default)
        
        Returns:
            Dictionary with keys:
                - jobId: The Dremio job ID
                - rowCount: Total number of rows
                - schema: Column definitions
                - rows: Result rows as list of dicts
        
        Raises:
            DremioQueryError: If the query fails
            DremioTimeoutError: If the query times out
        
        Example:
            >>> result = client.run_sql("SELECT * FROM my_table LIMIT 10")
            >>> for row in result["rows"]:
            ...     print(row)
        """
        # Submit query
        submit_result = self._submit_sql(sql, context)
        job_id = submit_result.get("id")
        
        if not job_id:
            raise DremioQueryError("No job ID returned from query submission", sql=sql)
        
        # Wait for completion
        final_status = self._wait_for_job(job_id, timeout)
        job_state = final_status.get("jobState", "")
        
        if job_state == "FAILED":
            raise DremioQueryError(
                final_status.get("errorMessage", "Query failed"),
                job_id=job_id,
                sql=sql,
            )
        
        if job_state == "CANCELED":
            raise DremioQueryError("Query was canceled", job_id=job_id, sql=sql)
        
        # Get results
        results = self._get_job_results(job_id, limit=limit)
        
        return {
            "jobId": job_id,
            "rowCount": results.get("rowCount", 0),
            "schema": results.get("schema", []),
            "rows": results.get("rows", []),
        }
    
    def run_dml(
        self,
        sql: str,
        context: Optional[list[str]] = None,
        timeout: int = None,
    ) -> dict[str, Any]:
        """
        Execute a DML statement (INSERT, UPDATE, DELETE, MERGE).
        
        Args:
            sql: SQL DML statement to execute
            context: Optional query context path
            timeout: Query timeout in seconds
        
        Returns:
            Dictionary with keys:
                - jobId: The Dremio job ID
                - state: Final job state
                - rowsAffected: Number of rows affected (if available)
        
        Raises:
            DremioQueryError: If the DML statement fails
            DremioTimeoutError: If the operation times out
        
        Example:
            >>> result = client.run_dml("INSERT INTO my_table VALUES (1, 'test')")
            >>> print(f"Affected rows: {result.get('rowsAffected', 'unknown')}")
        """
        # Submit DML
        submit_result = self._submit_sql(sql, context)
        job_id = submit_result.get("id")
        
        if not job_id:
            raise DremioQueryError("No job ID returned from DML submission", sql=sql)
        
        # Wait for completion
        final_status = self._wait_for_job(job_id, timeout)
        job_state = final_status.get("jobState", "")
        
        if job_state == "FAILED":
            raise DremioQueryError(
                final_status.get("errorMessage", "DML statement failed"),
                job_id=job_id,
                sql=sql,
            )
        
        if job_state == "CANCELED":
            raise DremioQueryError("DML statement was canceled", job_id=job_id, sql=sql)
        
        return {
            "jobId": job_id,
            "state": job_state,
            "rowsAffected": final_status.get("outputRecords"),
        }
    
    def explain(self, sql: str, context: Optional[list[str]] = None) -> dict[str, Any]:
        """
        Get the execution plan for a SQL query.
        
        Args:
            sql: SQL query to explain (without EXPLAIN prefix)
            context: Optional query context path
        
        Returns:
            Dictionary with keys:
                - jobId: The Dremio job ID
                - plan: The execution plan rows
        
        Raises:
            DremioQueryError: If explain fails
        
        Example:
            >>> plan = client.explain("SELECT * FROM my_table WHERE id > 100")
            >>> for row in plan["plan"]:
            ...     print(row)
        """
        explain_sql = f"EXPLAIN PLAN FOR {sql}"
        result = self.run_sql(explain_sql, limit=1000, context=context)
        
        return {
            "jobId": result["jobId"],
            "plan": result["rows"],
        }
    
    # =========================================================================
    # Discovery
    # =========================================================================
    
    def search(self, query: str, max_results: int = 10) -> list[dict[str, Any]]:
        """
        Search for datasets (tables/views) in the catalog.
        
        Uses Dremio's catalog search endpoint for semantic search.
        
        Args:
            query: Search query (natural language or keywords)
            max_results: Maximum number of results to return
        
        Returns:
            List of matching datasets with metadata
        
        Example:
            >>> datasets = client.search("customer orders")
            >>> for ds in datasets:
            ...     print(ds["path"])
        """
        result = self.api_request(
            "GET",
            "/api/v3/catalog/search",
            params={"query": query, "limit": max_results}
        )
        return result.get("data", result.get("results", []))
    
    def get_schema(self, *path_components: str) -> dict[str, Any]:
        """
        Get the schema (columns) for a table or view.
        
        Args:
            *path_components: Path components to the dataset
                              e.g., get_schema("source", "schema", "table")
        
        Returns:
            Dictionary with keys:
                - path: The full path as list
                - entityType: Type of entity (PHYSICAL_DATASET, VIRTUAL_DATASET)
                - columns: List of Column info dicts with name, type, typeInfo
                - wiki: Wiki content if available
        
        Raises:
            DremioNotFoundError: If the path doesn't exist
            DremioError: If the path is not a table/view
        
        Example:
            >>> schema = client.get_schema("my_source", "my_table")
            >>> for col in schema["columns"]:
            ...     print(f"{col['name']}: {col['type']}")
        """
        if not path_components:
            raise DremioError("At least one path component is required")
        
        encoded_path = "/".join(quote(p, safe="") for p in path_components)
        result = self.api_request("GET", f"/api/v3/catalog/by-path/{encoded_path}")
        
        entity_type = result.get("entityType", "")
        
        if entity_type not in ("dataset", "PHYSICAL_DATASET", "VIRTUAL_DATASET"):
            raise DremioError(f"Entity at path is not a table/view: {entity_type}")
        
        fields = result.get("fields", [])
        return {
            "path": list(path_components),
            "entityType": entity_type,
            "columns": [
                {
                    "name": f.get("name"),
                    "type": f.get("type", {}).get("name", "UNKNOWN"),
                    "typeInfo": f.get("type", {}),
                }
                for f in fields
            ],
            "wiki": result.get("wiki"),
        }
    
    def get_function(self, name: str) -> dict[str, Any]:
        """
        Get documentation for a SQL function.
        
        Returns syntax and description from the built-in function catalog.
        
        Args:
            name: Function name (case-insensitive)
        
        Returns:
            Dictionary with keys:
                - name: Normalized function name
                - syntax: Function syntax
                - description: Brief description
            Or if not found:
                - name: Normalized function name
                - found: False
                - suggestion: Suggestion to check docs
        
        Example:
            >>> func = client.get_function("date_trunc")
            >>> print(func["syntax"])
            DATE_TRUNC(unit, timestamp)
        """
        name_upper = name.upper()
        
        if name_upper in FUNCTION_DOCS:
            return {
                "name": name_upper,
                "found": True,
                **FUNCTION_DOCS[name_upper],
            }
        else:
            return {
                "name": name_upper,
                "found": False,
                "suggestion": (
                    f"Function '{name}' not found in built-in documentation. "
                    "Try querying INFORMATION_SCHEMA or check Dremio docs."
                ),
            }
    
    def list_functions(self) -> dict[str, Any]:
        """
        List all documented SQL functions.
        
        Returns:
            Dictionary with keys:
                - functions: Sorted list of function names
                - count: Total number of functions
        
        Example:
            >>> funcs = client.list_functions()
            >>> print(f"Available: {funcs['count']} functions")
        """
        return {
            "functions": sorted(FUNCTION_DOCS.keys()),
            "count": len(FUNCTION_DOCS),
        }
    
    # =========================================================================
    # Analysis
    # =========================================================================
    
    def get_lineage(self, *path_components: str) -> dict[str, Any]:
        """
        Get data lineage for a table or view.
        
        Shows upstream dependencies and downstream dependents.
        
        Args:
            *path_components: Path components to the dataset
        
        Returns:
            Dictionary with keys:
                - path: The full path as list
                - entityId: Dremio entity ID
                - entityType: Type of entity
                - lineage: Lineage graph data (if available)
                - error: Error message if lineage unavailable
        
        Note:
            Lineage may require Enterprise edition or specific configuration.
        
        Example:
            >>> lineage = client.get_lineage("my_source", "my_view")
            >>> if "lineage" in lineage:
            ...     print(lineage["lineage"])
        """
        if not path_components:
            raise DremioError("At least one path component is required")
        
        encoded_path = "/".join(quote(p, safe="") for p in path_components)
        entity = self.api_request("GET", f"/api/v3/catalog/by-path/{encoded_path}")
        
        entity_id = entity.get("id")
        if not entity_id:
            raise DremioError("Could not get entity ID")
        
        # Try graph endpoint first, then lineage endpoint
        try:
            lineage = self.api_request("GET", f"/api/v3/catalog/{entity_id}/graph")
        except DremioError:
            try:
                lineage = self.api_request("GET", f"/api/v3/lineage/{entity_id}")
            except DremioError:
                return {
                    "path": list(path_components),
                    "entityId": entity_id,
                    "entityType": entity.get("entityType"),
                    "error": "Lineage not available for this entity",
                    "note": "Lineage may require Enterprise edition or specific configuration",
                }
        
        return {
            "path": list(path_components),
            "entityId": entity_id,
            "entityType": entity.get("entityType"),
            "lineage": lineage,
        }
    
    def get_jobs(
        self,
        hours: int = 24,
        limit: int = 100,
        user: str = None,
    ) -> dict[str, Any]:
        """
        Get recent job history with summary statistics.
        
        Args:
            hours: Number of hours to look back (default: 24)
            limit: Maximum jobs to retrieve (default: 100)
            user: Filter by specific user (optional)
        
        Returns:
            Dictionary with keys:
                - totalJobs: Number of jobs found
                - byState: Count by job state (COMPLETED, FAILED, etc.)
                - byQueryType: Count by query type
                - jobs: List of JobInfo dicts
        
        Example:
            >>> jobs = client.get_jobs(hours=1)
            >>> print(f"Found {jobs['totalJobs']} jobs in the last hour")
            >>> print(f"Failed: {jobs['byState'].get('FAILED', 0)}")
        """
        params = {
            "limit": limit,
            "orderBy": "st",
            "order": "DESCENDING",
        }
        
        if user:
            params["filter"] = f'usr=="{user}"'
        
        result = self.api_request("GET", "/api/v3/jobs", params=params)
        jobs = result.get("jobs", [])
        
        # Filter by time
        if hours:
            cutoff = datetime.utcnow() - timedelta(hours=hours)
            cutoff_ms = int(cutoff.timestamp() * 1000)
            jobs = [j for j in jobs if j.get("startTime", 0) >= cutoff_ms]
        
        # Build summary
        summary = {
            "totalJobs": len(jobs),
            "byState": {},
            "byQueryType": {},
            "jobs": [],
        }
        
        for job in jobs:
            state = job.get("state", "UNKNOWN")
            summary["byState"][state] = summary["byState"].get(state, 0) + 1
            
            qtype = job.get("queryType", "UNKNOWN")
            summary["byQueryType"][qtype] = summary["byQueryType"].get(qtype, 0) + 1
            
            summary["jobs"].append({
                "id": job.get("id"),
                "state": state,
                "queryType": qtype,
                "user": job.get("user"),
                "startTime": job.get("startTime"),
                "endTime": job.get("endTime"),
                "duration": job.get("duration"),
                "rowCount": job.get("outputRecords"),
                "description": job.get("description", "")[:100],
            })
        
        return summary
    
    def analyze_profile(self, job_id: str) -> dict[str, Any]:
        """
        Analyze the performance profile for a completed job.
        
        Returns detailed timing and resource usage information.
        
        Args:
            job_id: The Dremio job ID to analyze
        
        Returns:
            Dictionary with keys:
                - jobId: The job ID
                - job: Basic job info (state, type, duration, etc.)
                - profile: Performance metrics (if available)
                    - planningTimeMs: Time spent planning
                    - executionTimeMs: Time spent executing
                    - peakMemoryBytes: Peak memory usage
                    - outputRecords: Records produced
                    - operatorCount: Number of operators
                    - slowestOperators: Top 5 slowest operators
        
        Example:
            >>> profile = client.analyze_profile("abc-123-def")
            >>> print(f"Planning: {profile['profile'].get('planningTimeMs')}ms")
        """
        # Get job details
        job = self.api_request("GET", f"/api/v3/job/{job_id}")
        
        analysis = {
            "jobId": job_id,
            "job": {
                "state": job.get("jobState"),
                "queryType": job.get("queryType"),
                "startTime": job.get("startTime"),
                "endTime": job.get("endTime"),
                "duration": job.get("duration"),
                "user": job.get("user"),
                "sql": job.get("sql"),
            },
            "profile": {},
        }
        
        # Try to get profile data
        try:
            profile = self.api_request("GET", f"/api/v3/job/{job_id}/profile")
        except DremioError as e:
            analysis["profileError"] = str(e)
            return analysis
        
        # Extract profile metrics
        if isinstance(profile, dict):
            if "planningStart" in profile and "planningEnd" in profile:
                analysis["profile"]["planningTimeMs"] = (
                    profile["planningEnd"] - profile["planningStart"]
                )
            
            if "executionStart" in profile and "executionEnd" in profile:
                analysis["profile"]["executionTimeMs"] = (
                    profile["executionEnd"] - profile["executionStart"]
                )
            
            if "peakMemory" in profile:
                analysis["profile"]["peakMemoryBytes"] = profile["peakMemory"]
            
            if "outputRecords" in profile:
                analysis["profile"]["outputRecords"] = profile["outputRecords"]
            
            # Operator profiles
            operators = profile.get("operatorProfiles", profile.get("fragmentProfiles", []))
            if operators:
                analysis["profile"]["operatorCount"] = len(operators)
                
                slowest = sorted(
                    [op for op in operators if isinstance(op, dict)],
                    key=lambda x: x.get("processTime", x.get("setupTime", 0)),
                    reverse=True
                )[:5]
                
                analysis["profile"]["slowestOperators"] = [
                    {
                        "name": op.get("operatorName", op.get("name", "unknown")),
                        "processTime": op.get("processTime"),
                        "records": op.get("recordsProcessed", op.get("outputRecords")),
                    }
                    for op in slowest
                ]
        
        return analysis
    
    # =========================================================================
    # Catalog Navigation
    # =========================================================================
    
    def get_catalog(self, path: Optional[list[str]] = None) -> dict[str, Any]:
        """
        Get catalog contents at a given path.
        
        Args:
            path: Optional path components. If None, returns root catalog.
        
        Returns:
            Dictionary with entity information and children
        
        Example:
            >>> root = client.get_catalog()
            >>> for child in root.get("children", []):
            ...     print(child["path"])
        """
        if path:
            encoded_path = "/".join(quote(p, safe="") for p in path)
            return self.api_request("GET", f"/api/v3/catalog/by-path/{encoded_path}")
        else:
            return self.api_request("GET", "/api/v3/catalog")
    
    def get_entity_by_id(self, entity_id: str) -> dict[str, Any]:
        """
        Get a catalog entity by its ID.
        
        Args:
            entity_id: The Dremio entity ID
        
        Returns:
            Entity details dictionary
        """
        return self.api_request("GET", f"/api/v3/catalog/{entity_id}")
    
    # =========================================================================
    # Utility Methods
    # =========================================================================
    
    def query_info_schema(
        self,
        table: str,
        where: str = None,
        limit: int = 500,
    ) -> dict[str, Any]:
        """
        Query INFORMATION_SCHEMA tables.
        
        Args:
            table: Table name (TABLES, COLUMNS, SCHEMATA, VIEWS, CATALOGS)
            where: Optional WHERE clause (without WHERE keyword)
            limit: Maximum rows to return
        
        Returns:
            Query result dict with rows
        
        Example:
            >>> tables = client.query_info_schema("TABLES", "TABLE_NAME LIKE 'customer%'")
        """
        sql = f"SELECT * FROM INFORMATION_SCHEMA.{table}"
        if where:
            sql += f" WHERE {where}"
        sql += f" LIMIT {limit}"
        
        return self.run_sql(sql, limit=limit)
    
    def test_connection(self) -> dict[str, Any]:
        """
        Test the connection to Dremio.
        
        Returns:
            Dictionary with connection status and server info
        
        Example:
            >>> status = client.test_connection()
            >>> if status["connected"]:
            ...     print("Connected successfully!")
        """
        try:
            result = self.run_sql("SELECT 1 AS connection_test", limit=1)
            return {
                "connected": True,
                "url": self.url,
                "jobId": result.get("jobId"),
            }
        except DremioError as e:
            return {
                "connected": False,
                "url": self.url,
                "error": str(e),
            }


# =============================================================================
# Module-level convenience functions (backward compatibility)
# =============================================================================

_default_client: Optional[DremioClient] = None


def _get_default_client() -> DremioClient:
    """Get or create the default client."""
    global _default_client
    if _default_client is None:
        _default_client = DremioClient()
    return _default_client


def get_config() -> tuple[str, str]:
    """Get Dremio URL and PAT from environment (legacy compatibility)."""
    import sys
    url = os.environ.get("DREMIO_URL")
    pat = os.environ.get("DREMIO_PAT")
    
    if not url:
        print("Error: DREMIO_URL environment variable not set", file=sys.stderr)
        sys.exit(1)
    if not pat:
        print("Error: DREMIO_PAT environment variable not set", file=sys.stderr)
        sys.exit(1)
    
    return url.rstrip("/"), pat


def api_request(
    method: str,
    endpoint: str,
    data: Optional[dict] = None,
    params: Optional[dict] = None,
) -> dict[str, Any]:
    """Make API request (legacy compatibility)."""
    try:
        return _get_default_client().api_request(method, endpoint, data, params)
    except DremioError as e:
        return {"error": str(e)}


def submit_sql(sql: str, context: Optional[list[str]] = None) -> dict[str, Any]:
    """Submit SQL query (legacy compatibility)."""
    try:
        return _get_default_client()._submit_sql(sql, context)
    except DremioError as e:
        return {"error": str(e)}


def get_job_results(job_id: str, offset: int = 0, limit: int = 500) -> dict[str, Any]:
    """Get job results (legacy compatibility)."""
    try:
        return _get_default_client()._get_job_results(job_id, offset, limit)
    except DremioError as e:
        return {"error": str(e)}


def get_job_status(job_id: str) -> dict[str, Any]:
    """Get job status (legacy compatibility)."""
    try:
        return _get_default_client()._get_job_status(job_id)
    except DremioError as e:
        return {"error": str(e)}


def wait_for_job(job_id: str, timeout_seconds: int = 300) -> dict[str, Any]:
    """Wait for job completion (legacy compatibility)."""
    try:
        return _get_default_client()._wait_for_job(job_id, timeout_seconds)
    except DremioTimeoutError as e:
        return {"error": str(e)}
    except DremioError as e:
        return {"error": str(e)}


def run_sql_and_get_results(sql: str, limit: int = 500) -> dict[str, Any]:
    """Run SQL and get results (legacy compatibility)."""
    try:
        return _get_default_client().run_sql(sql, limit=limit)
    except DremioError as e:
        return {"error": str(e), "sql": sql}


def format_results(result: dict[str, Any]) -> str:
    """Format query results as JSON."""
    return json.dumps(result, indent=2)


def print_results(result: dict[str, Any]) -> None:
    """Print formatted results to stdout."""
    print(format_results(result))


# =============================================================================
# CLI Entry Point
# =============================================================================

def main():
    """CLI entry point for basic testing."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Dremio REST API Client",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  dremio.py --test                              Test connection
  dremio.py --sql "SELECT 1"                    Run SQL query
  dremio.py --search "customer"                 Search catalog
  dremio.py --schema source schema table        Get table schema
  dremio.py --jobs --hours 1                    Recent jobs (last hour)
  dremio.py --profile JOB_ID                    Analyze job profile
        """,
    )
    
    parser.add_argument("--test", action="store_true", help="Test connection")
    parser.add_argument("--sql", help="SQL query to execute")
    parser.add_argument("--limit", type=int, default=500, help="Result limit")
    parser.add_argument("--search", help="Search catalog")
    parser.add_argument("--schema", nargs="+", help="Get schema for path")
    parser.add_argument("--jobs", action="store_true", help="Get recent jobs")
    parser.add_argument("--hours", type=int, default=24, help="Hours for job history")
    parser.add_argument("--profile", help="Analyze job profile by ID")
    parser.add_argument("--lineage", nargs="+", help="Get lineage for path")
    parser.add_argument("--function", help="Get function documentation")
    parser.add_argument("--list-functions", action="store_true", help="List all functions")
    
    args = parser.parse_args()
    
    try:
        client = DremioClient()
        
        if args.test:
            result = client.test_connection()
        elif args.sql:
            result = client.run_sql(args.sql, limit=args.limit)
        elif args.search:
            result = client.search(args.search)
        elif args.schema:
            result = client.get_schema(*args.schema)
        elif args.jobs:
            result = client.get_jobs(hours=args.hours)
        elif args.profile:
            result = client.analyze_profile(args.profile)
        elif args.lineage:
            result = client.get_lineage(*args.lineage)
        elif args.function:
            result = client.get_function(args.function)
        elif args.list_functions:
            result = client.list_functions()
        else:
            parser.print_help()
            return
        
        print(json.dumps(result, indent=2))
        
    except DremioError as e:
        import sys
        print(json.dumps({"error": str(e)}), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
