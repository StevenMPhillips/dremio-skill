# Task: Generic Help

Provide general assistance with SQL, Dremio, and data analysis.

## When to Use

Use this task when:
- Follow-up questions about previous work
- SQL concept explanations
- General database education
- Requests that don't fit structured formats
- Clarification questions
- Explaining capabilities

**Prefer this over rejection for ANY SQL/database/Dremio-related content.**

## Output Format

```json
{
  "text": "Markdown formatted response"
}
```

## Response Guidelines

- Use markdown formatting
- Include code examples when helpful
- Structure with headers for complex responses
- Be educational and helpful
- Suggest next steps when appropriate

## Example Responses

### SQL Explanation
```json
{
  "text": "## SQL Query Explanation\n\nThis query analyzes sales data...\n\n**Key Operations**:\n- Joins sales with customers\n- Aggregates by month\n\n**Performance Tips**:\n- Consider adding indexes\n- Filter early in the query"
}
```

### Search Guidance
```json
{
  "text": "## Table Search Results\n\nI couldn't find exact matches...\n\n**Next Steps**:\n1. Try different keywords\n2. Check available schemas\n3. Ask data team for guidance"
}
```

### Capability Explanation
```json
{
  "text": "## What I Can Help With\n\n- **Query data**: Run SQL and return results\n- **Generate SQL**: Convert questions to queries\n- **Explain SQL**: Break down complex queries\n- **Find tables**: Search the catalog\n- **Analyze performance**: Profile queries"
}
```
