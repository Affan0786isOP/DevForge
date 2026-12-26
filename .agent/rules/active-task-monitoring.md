# Monitor work within the authorized task

Use the host's native completion notifications for background jobs. If an expected result is late, inspect the job status and recent logs before assuming a hang. Preserve partial results, report failures and avoid duplicate launches. Use a bounded timeout for unattended checks.

For temporary servers, keep the process handle and verify its identity and ownership before stopping it. Close the listener gracefully and await exit. Only escalate for a confirmed child started for this task when authorized. A matching port, name or working directory alone never establishes ownership. Leave unrelated jobs running and ask before interrupting user work. On Windows, use a dedicated job object or equivalent scoped process supervision where available.

Track context and token usage when available. Distinguish estimates from measured usage. Prefer concise evidence and reuse prior results.
