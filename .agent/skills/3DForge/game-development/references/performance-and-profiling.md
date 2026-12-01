# Game performance and profiling

Use a target-aware measurement loop:
1. Record target hardware, resolution, quality settings, desired rate, and representative gameplay.
2. Capture CPU/GPU frame time, memory, draw calls, streaming, and network metrics as relevant.
3. Reproduce the dominant bottleneck in a representative build.
4. Change one meaningful cause and compare equivalent captures.
5. Check visual quality and regressions on target platforms.

Reference frame budgets: 30 FPS≈33.33 ms; 60≈16.67 ms; 90≈11.11 ms; 120≈8.33 ms. These are total frame times, not separate CPU/GPU allowances. Do not apply universal polygon/draw-call/memory ceilings.
