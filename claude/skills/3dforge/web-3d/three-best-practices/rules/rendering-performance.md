# Three.js rendering performance

Profile the target scene before optimizing. Inspect frame time, draw calls, overdraw, DPR, shader/material cost, texture bandwidth, and memory. Consider instancing/batching, LOD, culling, compressed assets, reduced DPR, and demand rendering only when the scene supports them. A draw-call or pixel-ratio limit is a budget to tune, not a universal pass/fail rule.
