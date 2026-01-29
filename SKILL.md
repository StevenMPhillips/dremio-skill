---
name: dremio
description: Query and explore Dremio data lakehouse. Use for SQL queries, table/view discovery, schema inspection, data lineage, job analysis, and query profile analysis against a Dremio instance.
---

# Dremio Skill

Interact with Dremio's REST API to run SQL, explore schemas, search for tables/views, analyze query performance, and more.

## Configuration

Set these environment variables:
- `DREMIO_URL` - Dremio instance URL (e.g., `https://dremio.example.com`)
- `DREMIO_PAT` - Personal Access Token for authentication

## Core Rules

1. **Double-quote identifiers**: All path components and SQL identifiers must be double-quoted
2. **No markup in SQL**: SQL text must be plain SQL without markdown code blocks
3. **Schema paths are lists**: When getting schema, use path components as separate strings
4. **Validate before executing**: Use `EXPLAIN PLAN FOR` or `LIMIT 1` to validate syntax
5. **Avoid personal views**: Paths starting with `@` are user-specific
6. **Consider all search results**: Semantic search isn't perfect; evaluate multiple matches
7. **Sample data first**: Query sample rows to understand table contents before writing complex queries
8. **Check wiki field**: Table/view descriptions contain valuable context
9. **Use current time context**: When users say "this month" or "this week", use current date
10. **Translate non-English**: Translate queries to English for search, respond in user's language

## Available Tools

### SQL Execution

| Script | Purpose |
|--------|---------|
| `scripts/run_sql.py` | Execute SELECT queries |
| `scripts/run_dml_sql.py` | Execute DML (INSERT/UPDATE/DELETE/MERGE) - requires DML permission |
| `scripts/run_explain_sql.py` | Get query execution plan |
| `scripts/select_from_info_schema.py` | Query INFORMATION_SCHEMA tables |

### Discovery & Schema

| Script | Purpose |
|--------|---------|
| `scripts/search_views_and_tables.py` | Semantic search for tables/views |
| `scripts/get_table_or_view_schema.py` | Get column definitions for a table/view |
| `scripts/get_function_description.py` | Get SQL function documentation |

### Analysis

| Script | Purpose |
|--------|---------|
| `scripts/get_lineage.py` | Get data lineage for a table/view |
| `scripts/get_recent_jobs_summary.py` | Get recent job history |
| `scripts/analyze_query_profile.py` | Analyze query performance profile |

## Usage Examples

### Find and query a table

```bash
# Search for relevant tables
./scripts/search_views_and_tables.py "customer orders"

# Get schema
./scripts/get_table_or_view_schema.py "Sales" "Orders"

# Run query
./scripts/run_sql.py 'SELECT * FROM "Sales"."Orders" LIMIT 10'
```

### Analyze query performance

```bash
# Get job ID from recent jobs
./scripts/get_recent_jobs_summary.py --hours 24

# Analyze specific job
./scripts/analyze_query_profile.py JOB_ID
```

## Task Reference Files

For detailed guidance on specific tasks, see:

- **SQL Answer**: [references/task-sql-answer.md](references/task-sql-answer.md) - Answer questions by running SQL
- **Generate SQL**: [references/task-generate-sql.md](references/task-generate-sql.md) - Generate SQL from natural language
- **Explain SQL**: [references/task-explain-sql.md](references/task-explain-sql.md) - Explain what SQL does
- **Find Tables**: [references/task-find-tables.md](references/task-find-tables.md) - Find relevant tables/views
- **Analyze Profile**: [references/task-analyze-profile.md](references/task-analyze-profile.md) - Analyze query performance
- **Visualization**: [references/task-visualization.md](references/task-visualization.md) - Create charts from data
- **Generic Help**: [references/task-generic.md](references/task-generic.md) - General Dremio/SQL assistance

## Tool Details

For detailed tool documentation, see [references/tools.md](references/tools.md).
