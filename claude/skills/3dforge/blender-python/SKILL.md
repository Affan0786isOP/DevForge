---
name: 3dforge-blender-python
description: Blender workflows, bpy/bmesh scripting, procedural modeling, batch processing, and headless automation.
---
# Blender Python
Check Blender runtime version and context. Prefer data API for repeatable edits; use operators when context is required. Make scripts idempotent where practical, isolate generated objects in a dedicated collection, and never delete or overwrite unrelated source assets. Validate active object/mode/selection for context-sensitive operators; use bmesh for mesh operations when appropriate and recalculate/check normals. Avoid fragile UI overrides in headless runs. Pin Blender for automation and test with the target executable.
**OBJ compatibility:** Blender 4.0+ uses `bpy.ops.wm.obj_import/obj_export`; older versions such as 3.6 use legacy `bpy.ops.import_scene.obj/export_scene.obj` when enabled. Detect version or state minimum; do not claim the 4.0 API supports Blender 3.0+.


Load [procedural-patterns.md](references/procedural-patterns.md) for procedural mesh and batch/headless patterns.
