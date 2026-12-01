---
name: 3dforge-web-3d
description: Route browser 3D tasks to Three.js or React Three Fiber guidance.
---
# Web 3D
Identify framework, Three.js/R3F versions, WebGL/WebGPU renderer, bundler, target browsers/devices, and whether React owns the scene. Use [Three.js guidance](three-best-practices/SKILL.md) for imperative Three.js; use [R3F guidance](r3f-best-practices/SKILL.md) for React Three Fiber. Do not load both by default or introduce React without reason.
Shared checks: scene/resource lifecycle and disposal, color management, resize/DPR, loading/error states, GPU memory, context loss, keyboard-accessible DOM controls, and a meaningful fallback for essential content.
