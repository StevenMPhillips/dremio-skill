# Dremio Tool Reference

## SQL Execution Tools

### runSql
Execute read-only SQL queries (SELECT, SHOW, DESCRIBE).

**Script:** `scripts/run_sql.py`

**Parameters:**
- `sql` - SQL query text (no markdown, plain SQL)

**Rules:**
- Only SELECT and read-only queries allowed
- If no active engine found, the error message should be included in response
- DML/DDL statements are rejected

### runDmlSql
Execute data modification queries (INSERT, UPDATE, DELETE, MERGE).

**Script:** `scripts/run_dml_sql.py`

**Parameters:**
- `sql` - SQL DML statement

**Notes:**
- Requires DML permission
- Use with caution - modifies data

### runExplainSql
Get query execution plan for validation or analysis.

**Script:** `scripts/run_explain_sql.py`

**Parameters:**
- `sql` - SQL query (WITHOUT "EXPLAIN" prefix - added automatically)

**Use cases:**
- Validate SQL syntax before execution
- Analyze query plan for optimization

### selectFromInfoSchema
Query INFORMATION_SCHEMA metadata tables.

**Script:** `scripts/select_from_info_schema.py`

**Parameters:**
- `sql` - Query against INFORMATION_SCHEMA

**Available tables:**
- `INFORMATION_SCHEMA.TABLES` - Table metadata
- `INFORMATION_SCHEMA.COLUMNS` - Column definitions
- `INFORMATION_SCHEMA.SCHEMATA` - Schema list
- `INFORMATION_SCHEMA.VIEWS` - View definitions
- `INFORMATION_SCHEMA.CATALOGS` - Catalog info

## Discovery Tools

### searchViewsAndTables
Semantic search for tables and views.

**Script:** `scripts/search_views_and_tables.py`

**Parameters:**
- `query` - Natural language search query

**Output:** List of matching tables/views with:
- Path
- Entity type
- Wiki/description
- Relevance score

**Tips:**
- Search isn't perfect - evaluate multiple results
- Check wiki field for context
- Consider sampling data from candidates

### getTableOrViewSchema
Get column definitions for a table or view.

**Script:** `scripts/get_table_or_view_schema.py`

**Parameters:**
- `path` - Path components as separate arguments

**Output:**
- Column names and types
- Wiki/documentation
- Entity type

### getFunctionDescription
Get SQL function documentation.

**Script:** `scripts/get_function_description.py`

**Parameters:**
- `name` - Function name (e.g., DATE_TRUNC, SUBSTRING)

**Use `--list`** to see all documented functions.

## Analysis Tools

### getLineage
Get data lineage showing dependencies.

**Script:** `scripts/get_lineage.py`

**Parameters:**
- `path` - Path components to table/view

**Output:**
- Upstream dependencies (sources)
- Downstream dependents (what uses this)

**Note:** May require Enterprise edition.

### getRecentJobsSummary
Get recent job history summary.

**Script:** `scripts/get_recent_jobs_summary.py`

**Parameters:**
- `--hours N` - Look back N hours (default: 24)
- `--limit N` - Max jobs to retrieve (default: 100)
- `--user USER` - Filter by username

**Output:**
- Job counts by state and type
- Individual job summaries

### analyzeQueryProfile
Analyze query performance profile.

**Script:** `scripts/analyze_query_profile.py`

**Parameters:**
- `job_id` - Job ID to analyze

**Output:**
- Planning and execution times
- Memory usage
- Slowest operators
- Records processed
