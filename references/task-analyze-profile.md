# Task: Analyze Query Profile

Analyze query performance and provide optimization recommendations.

## Goal

Examine a query's execution profile to identify bottlenecks and suggest improvements.

## Process

1. Get job details and profile
2. Analyze phase timing (planning, execution)
3. Identify slowest operators
4. Check memory usage
5. Examine data volumes
6. Provide recommendations

## Output Format

```json
{
  "title": "Query Performance Analysis",
  "summary": "High-level performance assessment",
  "metrics": {
    "totalTime": "Duration breakdown",
    "planningTime": "Time spent planning",
    "executionTime": "Time spent executing",
    "peakMemory": "Peak memory usage"
  },
  "bottlenecks": [
    {
      "operator": "Operator name",
      "issue": "What's slow",
      "recommendation": "How to improve"
    }
  ],
  "recommendations": [
    "Specific optimization suggestions"
  ]
}
```

## Common Bottlenecks

- **Large scans**: Add filters, use partitioning
- **Expensive joins**: Check join keys, consider denormalization
- **Sorting**: Add ORDER BY indexes
- **Memory spills**: Reduce data volume, increase memory
- **Network transfer**: Colocate data, reduce shuffle

## Analysis Focus Areas

1. Planning vs execution time ratio
2. Slowest operators (>10% of total time)
3. Data skew across fragments
4. Memory pressure and spills
5. I/O wait times
