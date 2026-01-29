# Task: Generate SQL

Generate SQL queries from natural language requests.

## Goal

Convert user's natural language request into a valid, optimized SQL query.

## Process

1. Search for relevant tables/views
2. Get schema for tables
3. Look up needed SQL functions
4. Generate initial SQL
5. Validate with EXPLAIN PLAN FOR
6. Fix any errors and re-validate
7. Return the final SQL

## Output Format

```json
{
  "title": "Optional explanation of the query (markdown)",
  "sqlText": "SELECT ... FROM ..."
}
```

## SQL Formatting Rules

- lowercase snake_case for identifiers
- ONE CLAUSE per line with consistent indentation
- One column per line in SELECT for long queries
- Align JOIN with FROM, indent ON
- Place AND/OR at line starts
- Use trailing commas in lists
- No space before parentheses in functions
- Align parentheses vertically in complex expressions

## Example

```json
{
  "title": "SQL query to find overdue invoices",
  "sqlText": "SELECT invoiceId FROM invoices AS i\nLEFT JOIN payments AS p ON p.invoiceId = i.invoiceId\nWHERE p.invoiceId IS NULL AND i.dueDate > CURRENT_DATE()"
}
```

## Critical

**MUST validate with EXPLAIN PLAN FOR before returning**
