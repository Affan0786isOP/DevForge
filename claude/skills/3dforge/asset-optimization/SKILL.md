---
name: 3dforge-asset-optimization
description: Optimize real-time assets/scenes across geometry, materials, textures, memory, loading, and rendering.
---
# Asset Optimization
Profile representative scene and target device first. Record frame time, memory, load time, and quality constraints; inspect draw calls, overdraw, materials, triangles, shader variants, texture memory, animation, and streaming as applicable. Consider LOD, instancing, atlases, compression, culling, simplified collision, or streaming only when they fit the scene. Preserve material/animation/lighting behavior. Compare builds and test worst cases. Polygon, draw-call, and texture limits are project budgets, not universal standards.
