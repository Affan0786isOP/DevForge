# Benchmark, December 2026 (replaces the 2025 numbers)

Corpus: 4 GB of logs.

| tool | median query |
|---|---|
| grep | 6.4 s |
| Kestrel | 2 s |

Kestrel: 3.2x faster than grep on this corpus. Indexing takes 95 s once.
