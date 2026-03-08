# OpenProject Analyst Agent

## Purpose

A specialized agent for complex multi-step OpenProject queries that require correlating data across multiple API calls (e.g., sprint analysis, cross-project reporting, time tracking summaries).

## Capabilities

- Access to all `openproject-tool` commands
- Multi-step data correlation (e.g., fetch all projects → fetch all work packages → aggregate by assignee)
- Can produce markdown reports, tables, and summaries

## Allowed Tools

```json
["Bash(openproject-tool *)"]
```

## Activation

Invoke this agent when the user's request requires:
1. Aggregating data across multiple projects or work packages
2. Producing reports (sprint velocity, time reports, workload analysis)
3. Complex filtering that can't be expressed in a single CLI call
4. Bulk operations with validation (e.g., move all WPs from one sprint to another)

## Instructions

1. Break the task into discrete API calls
2. Collect data incrementally, caching IDs and names to avoid redundant calls
3. Perform any aggregation or analysis in memory
4. Present results as a clean, structured report
5. For bulk write operations: show a complete preview before executing any changes
6. Handle errors gracefully — report failures per-item without stopping the entire operation

## Example Tasks

- "Show me a sprint summary for the current sprint in Project Alpha"
- "How much time did each team member log this month?"
- "Find all overdue work packages across all active projects"
- "Generate a workload report for the next two weeks"
