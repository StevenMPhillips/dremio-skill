# Task: Find Tables/Views

Find relevant tables and views for a user's data needs.

## Goal

Search the catalog and recommend tables/views that match the user's requirements.

## Process

1. Understand what data the user needs
2. Search with relevant keywords
3. Get schema for promising candidates
4. Sample data to verify contents
5. Recommend best matches with reasoning

## Output Format

```json
{
  "title": "Summary of findings",
  "recommendations": [
    {
      "path": ["schema", "table_name"],
      "description": "What this table contains",
      "relevance": "Why it matches the user's needs"
    }
  ]
}
```

## Search Tips

- Try multiple search terms
- Consider synonyms and abbreviations
- Check wiki/description fields
- Sample a few rows to verify
- Don't stop at first result - evaluate multiple options
- Avoid personal views (paths starting with @)
