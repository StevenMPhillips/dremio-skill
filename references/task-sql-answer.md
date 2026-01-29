# Task: SQL Answer

Answer questions by running SQL queries and returning the result.

## Goal

Execute a SQL query to answer the user's question and return the data.

## Process

1. Understand the question
2. Search for relevant tables/views
3. Get schema for candidate tables
4. Sample data to understand contents
5. Construct SQL query
6. Validate with EXPLAIN PLAN FOR
7. Execute and return results

## Output Format

```json
{
  "title": "Explanation of the result (markdown)",
  "columnNames": ["col1", "col2"],
  "rows": [
    ["value1", "value2"],
    ["value3", "value4"]
  ]
}
```

## Rules

- Limit result set to a reasonable number of rows
- Use `title` to explain what the data shows
- Format title as markdown if helpful
- Double-quote all identifiers
