---
name: 3jsforge-textures
description: Use when loading, sampling, configuring or optimizing Three.js textures, UVs, color spaces or render targets.
---

# 3JSForge Textures

If called directly, route through `AutoForge` once. In an active workflow, do not re-enter AutoForge.

Distinguish color from data maps. Choose sampling, compression, mipmaps and anisotropy for target quality and memory. Verify texture channels, UVs, render-target ownership and disposal.

Load [native API and examples](references/native-api.md) for the relevant API, [WebGPU and TSL](references/webgpu-tsl.md) only for a relevant renderer path, and [common mistakes](references/common-mistakes.md) before writing or changing code, and when debugging, porting or reviewing: they list the removed APIs and old signatures that training data still suggests. Read [shared renderer and lifecycle](../references/renderer-lifecycle.md) and [verification](../references/verification.md) as applicable. Do not assume source r188 matches the installed package.
