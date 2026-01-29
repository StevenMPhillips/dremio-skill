#!/usr/bin/env python3
#
# Copyright (C) 2017-2019 Dremio Corporation. This file is confidential and private property.
#
"""
Backward compatibility layer for dremio_client.py.

DEPRECATED: Use `from dremio import DremioClient` instead.

This module re-exports all the legacy functions from the new dremio module
for backward compatibility with existing scripts.
"""

# Re-export all legacy functions from the new module
from dremio import (
    # Legacy functions
    get_config,
    api_request,
    submit_sql,
    get_job_results,
    get_job_status,
    wait_for_job,
    run_sql_and_get_results,
    format_results,
    print_results,
    
    # New classes and exceptions (for gradual migration)
    DremioClient,
    DremioError,
    DremioConnectionError,
    DremioAuthError,
    DremioConfigError,
    DremioQueryError,
    DremioTimeoutError,
    DremioNotFoundError,
)

__all__ = [
    # Legacy
    'get_config',
    'api_request',
    'submit_sql',
    'get_job_results',
    'get_job_status',
    'wait_for_job',
    'run_sql_and_get_results',
    'format_results',
    'print_results',
    # New
    'DremioClient',
    'DremioError',
    'DremioConnectionError',
    'DremioAuthError',
    'DremioConfigError',
    'DremioQueryError',
    'DremioTimeoutError',
    'DremioNotFoundError',
]
