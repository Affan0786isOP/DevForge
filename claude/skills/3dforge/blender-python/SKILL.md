---
name: 3dforge-blender-python
description: Use when automating Blender or scripting scene, object, mesh, material, import/export, batch, or headless workflows with bpy or bmesh.
---
# Blender Python
## DevForge Orchestration (Mandatory)
- When this skill is invoked directly, invoke the `AutoForge` skill first to route the task through DevForge's central workflow, approval gates, and verification standards.
- If invoked within an already active AutoForge workflow, do not re-enter AutoForge; continue within that workflow. This prevents recursive orchestration.
- `AgentForge` is used only when AutoForge determines that subagents are actually needed. Do not invoke AgentForge for single-agent work.

Confirm the Blender executable/version, interactive versus background execution, file state, and intended output before scripting. Use `bpy.data` for direct data-block work; use `bpy.ops` when operator behavior is required. Operators are context-sensitive: inspect the active object, mode, selection, and area, and use `.poll()` or a deliberate context override where applicable.

Use explicit object/data references instead of depending on whichever object happens to be active. Keep generated data in a clearly named collection, make reruns predictable, and restrict cleanup to objects created or explicitly selected by the task. Avoid overwriting source files; write to a temporary destination, validate the result, then promote it.

For mesh operations, choose the data API or BMesh based on the operation. When using a standalone BMesh, create it, populate it from the mesh, write the result back, and free it. In Edit Mode, use the edit-mesh BMesh access/update path instead of treating it as an independent mesh copy.

For background automation, run the exact target Blender executable with explicit input/output paths, capture logs and exit status, and validate generated files. Test one representative scene before processing a batch.

**OBJ compatibility:** Blender 4.0 removed the previous Python OBJ importer/exporter; use `bpy.ops.wm.obj_import` and `bpy.ops.wm.obj_export` on Blender 4.0+. Older versions such as 3.6 may expose `bpy.ops.import_scene.obj` and `bpy.ops.export_scene.obj` when the legacy add-on is enabled. Check the actual runtime and available operators before choosing an API.

Official references:
- [Blender Python API quickstart](https://docs.blender.org/api/current/info_quickstart.html)
- [BMesh API](https://docs.blender.org/api/current/bmesh.html)
- [Blender 4.0 Python API release notes](https://developer.blender.org/docs/release_notes/4.0/python_api/)
