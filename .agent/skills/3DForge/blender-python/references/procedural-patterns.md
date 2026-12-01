# Blender procedural patterns

## Inputs and generated data
- Make scene inputs explicit: source objects, dimensions, units, parameters, collection, and output path.
- Keep generated objects and data-blocks identifiable through a dedicated collection and stable naming scheme.
- Make repeated runs deterministic where practical; handle name collisions deliberately rather than silently editing unrelated objects.
- Restrict deletion and replacement to data created by the current run or explicitly identified by the user.

## Mesh construction and editing
- Validate dimensions, indices, face winding, normals, transforms, and expected topology before writing mesh data.
- Use the direct mesh data API for straightforward construction; use BMesh when connectivity-aware editing operations are required.
- After edits, update the mesh and refresh dependent data where the API requires it.
- Check manifoldness and export readiness against the intended downstream use, not as universal geometry rules.

## Batch and background processing
- Pin and invoke the intended Blender executable; do not assume the system default is the project version.
- Write to a temporary output location, capture the process exit code and log, and verify output existence and nonzero size before promotion.
- Run one representative input first, then process the batch. Record failed inputs and keep their outputs separate from validated results.
