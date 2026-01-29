# Task: Explain SQL

Explain what a SQL query does in plain language.

## Goal

Break down a SQL query into stages that a non-technical user can understand.

## Process

1. Parse the SQL to identify constructs
2. Identify natural boundaries (CTEs, subqueries, JOINs)
3. Create hierarchical breakdown
4. Explain each stage in plain English
5. List result columns with descriptions
6. Extract all dataset paths used

## Output Format

```json
{
  "title": "Short title of the query",
  "description": "Plain English description",
  "stages": [
    {
      "name": "Stage name",
      "description": "What this stage does",
      "moreDetails": "Optional additional context",
      "startLine": 1,
      "startColumn": 1,
      "endLine": 5,
      "endColumn": 30
    }
  ],
  "resultColumns": [
    {
      "name": "column_name",
      "description": "What this column contains"
    }
  ],
  "usedDatasetPaths": [
    ["schema", "table_name"],
    ["catalog", "schema", "view_name"]
  ]
}
```

## Stage Breakdown Guidelines

- Each CTE (WITH ... AS) is a stage
- Each subquery is a stage
- Complex JOINs can be separate stages
- Start with innermost subqueries, work outward
- Explain data flow between stages

## Explanation Style

- Use plain language, avoid jargon
- Explain *what* the query does, not *how*
- Reference business concepts when possible
- Connect stages to show data flow
