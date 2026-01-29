# Task: Generate Visualization

Create charts and visualizations from data.

## Goal

Generate appropriate visualizations to represent query results.

## Process

1. Understand visualization request
2. Query the data
3. Determine appropriate chart type
4. Format data for visualization
5. Return chart specification

## Chart Type Selection

| Data Pattern | Recommended Chart |
|--------------|-------------------|
| Trend over time | Line chart |
| Comparison of values | Bar chart |
| Part of whole | Pie chart |
| Distribution | Histogram |
| Correlation | Scatter plot |
| Geographic | Map |

## Output Format

```json
{
  "title": "Chart title",
  "chartType": "bar|line|pie|scatter|histogram|map",
  "data": {
    "labels": ["A", "B", "C"],
    "datasets": [
      {
        "label": "Series 1",
        "data": [10, 20, 30]
      }
    ]
  },
  "options": {
    "xAxis": "X axis label",
    "yAxis": "Y axis label"
  }
}
```

## Best Practices

- Choose chart type based on data relationships
- Limit categories for readability (max 10-12)
- Use clear, descriptive titles
- Label axes appropriately
- Consider color accessibility
- Aggregate data when there are too many points
