# Shader validation
1. Compile with the project's actual compiler and target profiles.
2. Inspect warnings, variants, and resource/instruction statistics where available.
3. Test representative GPU tiers and APIs.
4. Compare visuals, including transparency, depth, normals, edges, and color space.
5. Profile to identify ALU, texture bandwidth, register pressure, or pipeline bottlenecks.
6. Change one cause and compare under equivalent conditions.
Branching, precision, texture-sampling, and variant rules are review prompts—not universal defect thresholds.
